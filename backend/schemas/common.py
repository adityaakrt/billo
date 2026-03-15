from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class BatchBase(BaseModel):
    total_files: int

class BatchCreate(BatchBase):
    pass

class BatchStatus(BaseModel):
    id: str
    created_at: datetime
    total_files: int
    processed_files: int
    failed_files: int
    status: str

    class Config:
        from_attributes = True

class DocumentBase(BaseModel):
    filename: str
    file_type: str

class DocumentOutput(DocumentBase):
    id: str
    batch_id: str
    domain: Optional[str]
    extracted_text: Optional[str]
    structured_data: Optional[str]
    confidence_score: Optional[float]
    processing_time_ms: Optional[int]
    status: str
    error_message: Optional[str]

    class Config:
        from_attributes = True

class ExportRequest(BaseModel):
    batch_id: str
    format: str # excel, json, csv
    doc_ids: Optional[List[str]] = None
