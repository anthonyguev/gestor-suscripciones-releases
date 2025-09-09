"""
Payment Model
"""
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, Enum, Date
from sqlalchemy.orm import relationship
from datetime import datetime, date
from .base import Base
import enum

class PaymentStatus(enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"

class PaymentMethod(Base):
    __tablename__ = 'payment_methods'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<PaymentMethod {self.name}>"

class BankAccount(Base):
    __tablename__ = 'bank_accounts'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False, unique=True)
    bank_name = Column(String(100))
    account_number = Column(String(50))
    account_type = Column(String(50))  # Ahorros, Corriente
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<BankAccount {self.name}>"

class Payment(Base):
    __tablename__ = 'payments'
    
    id = Column(Integer, primary_key=True)
    
    # Relations
    subscription_id = Column(Integer, ForeignKey('subscriptions.id'), nullable=False)
    client_id = Column(Integer, ForeignKey('clients.id'), nullable=False)
    payment_method_id = Column(Integer, ForeignKey('payment_methods.id'))
    bank_account_id = Column(Integer, ForeignKey('bank_accounts.id'))
    
    # Payment details
    amount = Column(Float, nullable=False)
    reference = Column(String(100))  # Alphanumeric reference
    payment_date = Column(Date)
    due_date = Column(Date, nullable=False)
    
    # Status
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    
    # Voucher/Receipt
    voucher_path = Column(String(500))  # Path to voucher image/document
    
    # Invoice/Receipt info
    document_type = Column(String(20))  # INVOICE or RECEIPT
    document_number = Column(String(50))
    document_path = Column(String(500))  # Path to generated document
    invoiced = Column(Boolean, default=False)
    invoice_date = Column(Date)  # Fecha de facturación
    receipted = Column(Boolean, default=False)
    receipt_date = Column(Date)  # Fecha de boleteo
    
    # Metadata
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    subscription = relationship("Subscription", back_populates="payments")
    client = relationship("Client", back_populates="payments")
    payment_method = relationship("PaymentMethod")
    bank_account = relationship("BankAccount")
    
    def __repr__(self):
        return f"<Payment {self.client.business_name} - {self.amount}>"
    
    @property
    def is_overdue(self):
        """Check if payment is overdue"""
        return self.status == PaymentStatus.PENDING and date.today() > self.due_date
    
    @property
    def days_overdue(self):
        """Calculate days overdue"""
        if self.is_overdue:
            delta = date.today() - self.due_date
            return delta.days
        return 0
    
    def mark_as_paid(self, payment_date=None, reference=None, payment_method_id=None, bank_account_id=None):
        """Mark payment as paid and generate next payment if applicable"""
        self.status = PaymentStatus.PAID
        self.payment_date = payment_date or date.today()
        
        if reference:
            self.reference = reference
        if payment_method_id:
            self.payment_method_id = payment_method_id
        if bank_account_id:
            self.bank_account_id = bank_account_id
        
        # Check if we need to generate next payment
        if self.subscription.auto_renew and self.subscription.status == 'active':
            # Calculate next payment date
            next_payment = Payment(
                subscription_id=self.subscription_id,
                client_id=self.client_id,
                amount=self.subscription.actual_price,
                due_date=self.subscription.next_billing_date,
                status=PaymentStatus.PENDING
            )
            return next_payment
        
        return None
    
    def generate_invoice(self, invoice_number=None):
        """Generate invoice for this payment"""
        from ..utils.document_generator import generate_invoice
        
        if not invoice_number:
            # Get next invoice number from config
            from ..controllers.document_controller import get_next_invoice_number
            invoice_number = get_next_invoice_number()
        
        self.document_type = "INVOICE"
        self.document_number = invoice_number
        self.invoiced = True
        
        # Generate PDF
        self.document_path = generate_invoice(self)
        
        return self.document_path
    
    def generate_receipt(self, receipt_number=None):
        """Generate receipt for this payment"""
        from ..utils.document_generator import generate_receipt
        
        if not receipt_number:
            # Get next receipt number from config
            from ..controllers.document_controller import get_next_receipt_number
            receipt_number = get_next_receipt_number()
        
        self.document_type = "RECEIPT"
        self.document_number = receipt_number
        self.invoiced = True
        
        # Generate PDF
        self.document_path = generate_receipt(self)
        
        return self.document_path
    
    def validate(self):
        """Validate payment data"""
        errors = []
        
        if not self.subscription_id:
            errors.append("Suscripción es requerida")
        
        if not self.client_id:
            errors.append("Cliente es requerido")
        
        if self.amount <= 0:
            errors.append("El monto debe ser mayor que 0")
        
        if not self.due_date:
            errors.append("Fecha de vencimiento es requerida")
        
        if self.reference and not self.reference.replace('-', '').isalnum():
            errors.append("La referencia debe ser alfanumérica")
        
        return errors
