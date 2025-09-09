"""
Provider Model
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Float, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base
import enum
from .client import DocumentType

class ProviderType(enum.Enum):
    SERVICE = "service"
    PRODUCT = "product"
    BOTH = "both"

class ProviderStatus(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"

class ProviderCategory(Base):
    __tablename__ = 'provider_categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    providers = relationship("Provider", back_populates="category")
    
    def __repr__(self):
        return f"<ProviderCategory {self.name}>"

class Provider(Base):
    __tablename__ = 'providers'
    
    id = Column(Integer, primary_key=True)
    
    # Document info
    document_type = Column(Enum(DocumentType), nullable=False)
    document_number = Column(String(20), unique=True, nullable=False)
    
    # Company info
    business_name = Column(String(200), nullable=False)  # Razón social
    commercial_name = Column(String(200))  # Nombre comercial
    legal_representative = Column(String(200))
    
    # Contact info
    address = Column(Text)
    phone = Column(String(50))
    email = Column(String(100))
    
    # Category
    category_id = Column(Integer, ForeignKey('provider_categories.id'))
    
    # Additional info
    service_type = Column(String(200))  # Type of service provided
    additional_details = Column(Text)
    logo_path = Column(String(500))  # Path to logo image
    
    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    category = relationship("ProviderCategory", back_populates="providers")
    expenses = relationship("Expense", back_populates="provider", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Provider {self.business_name} ({self.document_number})>"
    
    @property
    def display_name(self):
        """Get display name for UI"""
        return self.commercial_name or self.business_name
    
    @property
    def total_expenses(self):
        """Calculate total expenses from this provider"""
        return sum(e.total for e in self.expenses)
    
    @property
    def pending_expenses(self):
        """Get pending expenses"""
        from .expense import ExpenseStatus
        return [e for e in self.expenses if e.status == ExpenseStatus.PENDING]
    
    def validate(self):
        """Validate provider data"""
        errors = []
        
        if not self.document_number:
            errors.append("Número de documento es requerido")
        
        if self.document_type == DocumentType.DNI and len(self.document_number) != 8:
            errors.append("DNI debe tener 8 dígitos")
        elif self.document_type == DocumentType.RUC and len(self.document_number) != 11:
            errors.append("RUC debe tener 11 dígitos")
        
        if not self.business_name:
            errors.append("Razón social es requerida")
        
        return errors
