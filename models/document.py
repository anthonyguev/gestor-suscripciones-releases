"""
Document Model for attachments and generated documents
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base
import enum

class DocumentType(enum.Enum):
    LOGO = "logo"
    VOUCHER = "voucher"
    INVOICE = "invoice"
    RECEIPT = "receipt"
    CONTRACT = "contract"
    OTHER = "other"

class Document(Base):
    __tablename__ = 'documents'
    
    id = Column(Integer, primary_key=True)
    
    # Relations
    client_id = Column(Integer, ForeignKey('clients.id'))
    provider_id = Column(Integer, ForeignKey('providers.id'))
    payment_id = Column(Integer, ForeignKey('payments.id'))
    expense_id = Column(Integer, ForeignKey('expenses.id'))
    
    # Document info
    document_type = Column(Enum(DocumentType), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)  # Size in bytes
    mime_type = Column(String(100))
    
    # Metadata
    description = Column(Text)
    uploaded_by = Column(Integer, ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    client = relationship("Client", back_populates="documents")
    
    def __repr__(self):
        return f"<Document {self.file_name}>"
