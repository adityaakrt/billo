from sqlalchemy import Column, Integer, String, Enum, Float, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
import datetime
import uuid
from .db import Base

class Batch(Base):
    __tablename__ = "batches"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    total_files = Column(Integer, default=0)
    processed_files = Column(Integer, default=0)
    failed_files = Column(Integer, default=0)
    status = Column(String)  # pending, processing, completed, failed

    documents = relationship("Document", back_populates="batch")

class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    batch_id = Column(String, ForeignKey("batches.id"))
    filename = Column(String)
    file_type = Column(String) # pdf, docx, png, txt
    domain = Column(String) # resume, medical, legal, general
    extracted_text = Column(Text)
    structured_data = Column(Text) # JSON string
    confidence_score = Column(Float)
    processing_time_ms = Column(Integer)
    status = Column(String) # pending, processing, success, failed
    error_message = Column(Text, nullable=True)

    batch = relationship("Batch", back_populates="documents")
