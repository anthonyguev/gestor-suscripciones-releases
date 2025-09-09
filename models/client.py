"""
Client Model
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base
import enum

class DocumentType(enum.Enum):
    DNI = "DNI"
    RUC = "RUC"
    CE = "CE"  # Carnet de Extranjería
    PASSPORT = "PASSPORT"
    OTHER = "OTHER"  # Otros tipos de documento

class Client(Base):
    __tablename__ = 'clients'
    
    id = Column(Integer, primary_key=True)
    document_type = Column(Enum(DocumentType), nullable=False)
    document_number = Column(String(20), unique=True, nullable=False)
    business_name = Column(String(200), nullable=False)  # Razón social
    commercial_name = Column(String(200))  # Nombre comercial
    legal_representative = Column(String(200))
    address = Column(Text)
    additional_details = Column(Text)
    phone = Column(String(50))
    email = Column(String(100))
    logo_path = Column(String(500))  # Path to logo image
    
    # Financial preferences
    default_payment_method_id = Column(Integer)
    default_bank_account_id = Column(Integer)
    
    # Status and dates
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="client", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="client", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="client", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Client {self.business_name} ({self.document_number})>"
    
    @property
    def display_name(self):
        """Get display name for UI"""
        return self.commercial_name or self.business_name
    
    @property
    def active_subscriptions(self):
        """Get active subscriptions"""
        from .subscription import SubscriptionStatus
        return [s for s in self.subscriptions if s.status == SubscriptionStatus.ACTIVE]
    
    @property
    def total_debt(self):
        """Calculate total pending payments"""
        from .payment import PaymentStatus
        return sum(p.amount for p in self.payments if p.status == PaymentStatus.PENDING)
    
    @property
    def total_paid(self):
        """Calculate total paid amount"""
        from .payment import PaymentStatus
        return sum(p.amount for p in self.payments if p.status == PaymentStatus.PAID)
    
    def validate(self):
        """Validate client data"""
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
