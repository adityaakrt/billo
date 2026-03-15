import shutil
import os
import time
import json
import uuid
from typing import List
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database.db import engine, get_db, SessionLocal
from .database import models
from .schemas import common
from .extraction.pdf_extractor import extract_text_from_pdf
from .extraction.docx_extractor import extract_text_from_docx
from .extraction.ocr_extractor import extract_text_from_image
from .extraction.text_cleaner import clean_text
from .models.domain_classifier import DomainClassifierWrapper
from .models.adapter_manager import AdapterManager
from .models.ner_extractor import NERExtractor

# Initialize DB
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Universal Document Intelligence System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy load models for worker
classifier = None
adapter_manager = None
ner_extractor = None

def get_models():
    global classifier, adapter_manager, ner_extractor
    if classifier is None:
        classifier = DomainClassifierWrapper()
        adapter_manager = AdapterManager()
        ner_extractor = NERExtractor()
    return classifier, adapter_manager, ner_extractor

def process_document(doc_id: str):
    db = SessionLocal()
    try:
        doc = db.query(models.Document).filter(models.Document.id == doc_id).first()
        if not doc:
            return

        doc.status = "processing"
        db.commit()

        start_time = time.time()

        # 1. Extraction
        file_path = f"temp_{doc.id}_{doc.filename}"
        text = ""
        if doc.file_type == "pdf":
            text = extract_text_from_pdf(file_path)
        elif doc.file_type == "docx":
            text = extract_text_from_docx(file_path)
        elif doc.file_type in ["png", "jpg", "jpeg"]:
            text = extract_text_from_image(file_path)
        elif doc.file_type in ["txt"]:
            if os.path.exists(file_path):
                with open(file_path, "r") as f:
                    text = f.read()

        if not text:
            doc.status = "failed"
            doc.error_message = "Extraction failed"
            db.commit()
            return

        text = clean_text(text)
        doc.extracted_text = text

        # 2. Domain Classification
        cls, adapter, ner = get_models()
        domain, confidence = cls.predict(text)
        doc.domain = domain
        doc.confidence_score = confidence

        # 3. NER and Structured Data
        entities = ner.extract(text, domain)
        structured = ner.structure_results(text, domain, entities)
        doc.structured_data = json.dumps(structured)

        doc.processing_time_ms = int((time.time() - start_time) * 1000)
        doc.status = "success"

        # Update batch progress
        batch = db.query(models.Batch).filter(models.Batch.id == doc.batch_id).first()
        batch.processed_files += 1
        if batch.processed_files + batch.failed_files == batch.total_files:
            batch.status = "completed"

        db.commit()

        # Cleanup temp file
        if os.path.exists(file_path):
            os.remove(file_path)

    except Exception as e:
        db.rollback()
        doc = db.query(models.Document).filter(models.Document.id == doc_id).first()
        if doc:
            doc.status = "failed"
            doc.error_message = str(e)
            batch = db.query(models.Batch).filter(models.Batch.id == doc.batch_id).first()
            batch.failed_files += 1
            db.commit()
    finally:
        db.close()

@app.post("/api/upload", response_model=dict)
async def upload_files(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    batch_id = str(uuid.uuid4())
    batch = models.Batch(id=batch_id, total_files=len(files), status="processing")
    db.add(batch)

    doc_ids = []
    for file in files:
        doc_id = str(uuid.uuid4())
        file_type = file.filename.split(".")[-1].lower()

        db_doc = models.Document(
            id=doc_id,
            batch_id=batch_id,
            filename=file.filename,
            file_type=file_type,
            status="pending"
        )
        db.add(db_doc)

        # Save file temporarily
        temp_path = f"temp_{doc_id}_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        doc_ids.append(doc_id)

    db.commit()

    # Queue tasks
    for d_id in doc_ids:
        background_tasks.add_task(process_document, d_id)

    return {
        "batch_id": batch_id,
        "file_count": len(files),
        "estimated_time": len(files) * 2 # 2s per file heuristic
    }

@app.get("/api/status/{batch_id}", response_model=common.BatchStatus)
async def get_batch_status(batch_id: str, db: Session = Depends(get_db)):
    batch = db.query(models.Batch).filter(models.Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    return batch

@app.get("/api/results/{batch_id}", response_model=List[common.DocumentOutput])
async def get_batch_results(batch_id: str, db: Session = Depends(get_db)):
    docs = db.query(models.Document).filter(models.Document.batch_id == batch_id).all()
    return docs

@app.post("/api/compare")
async def compare_documents(body: dict, db: Session = Depends(get_db)):
    doc_ids = body.get("doc_ids", [])
    docs = db.query(models.Document).filter(models.Document.id.in_(doc_ids)).all()
    return {
        "comparison_scores": {doc.id: 0.85 for doc in docs},
        "shared_traits": ["Skills", "Education"] if len(docs) > 1 else [],
        "unique_traits": {doc.id: ["Experience"] for doc in docs}
    }

@app.post("/api/export")
async def export_data(request: common.ExportRequest, db: Session = Depends(get_db)):
    return {
        "download_url": f"/api/download/{request.batch_id}.{request.format}",
        "message": f"Exporting {request.format} for batch {request.batch_id}"
    }

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
