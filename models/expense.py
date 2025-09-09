"""Expense Model"""
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, Date, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime, date
from .base import Base
import enum

class ExpenseCategoryType(enum.Enum):
    OFFICE = "office"
    SOFTWARE = "software"
    HOSTING = "hosting"
    MARKETING = "marketing"
    UTILITIES = "utilities"
    SALARIES = "salaries"
    TAXES = "taxes"
    OTHER = "other"

class ExpenseStatus(enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"

class ExpenseCategory(Base):
    __tablename__ = 'expense_categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    expenses = relationship("Expense", back_populates="category")
    
    def __repr__(self):
        return f"<ExpenseCategory {self.name}>"

class Expense(Base):
    __tablename__ = 'expenses'
    
    id = Column(Integer, primary_key=True)
    
    # Relations
    provider_id = Column(Integer, ForeignKey('providers.id'), nullable=False)
    category_id = Column(Integer, ForeignKey('expense_categories.id'))
    payment_method_id = Column(Integer, ForeignKey('payment_methods.id'))
    
    # Expense details
    expense_date = Column(Date, nullable=False)
    concept = Column(String(500), nullable=False)  # Description
    
    # Financial info
    subtotal = Column(Float, nullable=False)
    includes_igv = Column(Boolean, default=False)
    igv_percentage = Column(Float, default=18.0)
    igv_amount = Column(Float, default=0)
    total = Column(Float, nullable=False)
    
    # Payment info
    status = Column(Enum(ExpenseStatus), default=ExpenseStatus.PENDING)
    payment_date = Column(Date)
    reference = Column(String(100))
    
    # Documents
    invoice_path = Column(String(500))  # Path to provider's invoice/receipt
    
    # Metadata
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    provider = relationship("Provider", back_populates="expenses")
    category = relationship("ExpenseCategory", back_populates="expenses")
    payment_method = relationship("PaymentMethod")
    
    def __repr__(self):
        return f"<Expense {self.provider.business_name} - {self.concept} - {self.total}>"
    
    def calculate_total(self):
        """Calculate total based on subtotal and IGV settings"""
        # Ensure we have valid values
        if self.subtotal is None:
            self.subtotal = 0.0
        if self.igv_percentage is None:
            self.igv_percentage = 18.0
            
        if self.includes_igv:
            # Subtotal already includes IGV, calculate IGV amount for display
            self.total = self.subtotal
            # Calculate IGV amount from total
            if self.total and self.total > 0:
                self.igv_amount = self.total - (self.total / (1 + self.igv_percentage / 100))
            else:
                self.igv_amount = 0.0
        else:
            # Add IGV to subtotal
            self.igv_amount = self.subtotal * (self.igv_percentage / 100)
            self.total = self.subtotal + self.igv_amount
        
        # Ensure values are not None
        if self.total is None:
            self.total = 0.0
        if self.igv_amount is None:
            self.igv_amount = 0.0
            
        return self.total
    
    def mark_as_paid(self, payment_date=None, reference=None, payment_method_id=None):
        """Mark expense as paid"""
        self.status = ExpenseStatus.PAID
        self.payment_date = payment_date or date.today()
        
        if reference:
            self.reference = reference
        if payment_method_id:
            self.payment_method_id = payment_method_id
    
    def validate(self):
        """Validate expense data"""
        errors = []
        
        if not self.provider_id:
            errors.append("Proveedor es requerido")
        
        if not self.expense_date:
            errors.append("Fecha del gasto es requerida")
        
        if not self.concept:
            errors.append("Concepto/descripción es requerido")
        
        if self.subtotal <= 0:
            errors.append("El subtotal debe ser mayor que 0")
        
        if self.igv_percentage < 0:
            errors.append("El IGV no puede ser negativo")
        
        return errors
