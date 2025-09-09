"""
Subscription Model
"""
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, Enum, Date
from sqlalchemy.orm import relationship
from datetime import datetime, date
from .base import Base
import enum

class SubscriptionStatus(enum.Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    EXPIRED = "expired"

class BillingType(enum.Enum):
    BEFORE_PERIOD = "before"  # Cobro antes del período
    DURING_PERIOD = "during"  # Durante el período
    AFTER_PERIOD = "after"    # Después del período

class Subscription(Base):
    __tablename__ = 'subscriptions'
    
    id = Column(Integer, primary_key=True)
    
    # Relations
    client_id = Column(Integer, ForeignKey('clients.id'), nullable=False)
    plan_id = Column(Integer, ForeignKey('plans.id'), nullable=False)
    
    # Dates
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    
    # Advanced configuration
    days_before_invoice = Column(Integer, default=10)  # Days before/after to generate invoice
    billing_type = Column(Enum(BillingType), default=BillingType.BEFORE_PERIOD)
    prorate_enabled = Column(Boolean, default=False)
    billing_day = Column(Integer)  # Specific day of month for billing (1-31)
    
    # Status
    status = Column(Enum(SubscriptionStatus), default=SubscriptionStatus.ACTIVE)
    status_history = Column(Text)  # JSON field to store status changes
    
    # Financial
    custom_price = Column(Float)  # Override plan price if needed
    discount_percentage = Column(Float, default=0)
    discount_reason = Column(String(200))
    
    # Metadata
    notes = Column(Text)
    last_payment_date = Column(Date)
    last_payment_amount = Column(Float(precision=2))
    auto_renew = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    cancelled_at = Column(DateTime)
    cancellation_reason = Column(Text)
    
    # Relationships
    client = relationship("Client", back_populates="subscriptions")
    plan = relationship("Plan", back_populates="subscriptions")
    payments = relationship("Payment", back_populates="subscription", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Subscription {self.client.business_name} - {self.plan.name}>"
    
    @property
    def actual_price(self):
        """Get actual price considering custom price and discounts"""
        base_price = self.custom_price if self.custom_price else self.plan.total
        if self.discount_percentage:
            discount = base_price * (self.discount_percentage / 100)
            return base_price - discount
        return base_price
    
    @property
    def is_expired(self):
        """Check if subscription is expired"""
        return date.today() > self.end_date
    
    @property
    def days_until_expiry(self):
        """Calculate days until expiry"""
        delta = self.end_date - date.today()
        return delta.days
    
    @property
    def next_billing_date(self):
        """Calculate next billing date based on configuration"""
        from dateutil.relativedelta import relativedelta
        
        if self.billing_type == BillingType.BEFORE_PERIOD:
            billing_date = self.end_date - relativedelta(days=self.days_before_invoice)
        elif self.billing_type == BillingType.AFTER_PERIOD:
            billing_date = self.end_date + relativedelta(days=self.days_before_invoice)
        else:  # DURING_PERIOD
            billing_date = self.start_date + relativedelta(days=self.days_before_invoice)
        
        # Adjust to specific billing day if configured
        if self.billing_day:
            try:
                billing_date = billing_date.replace(day=self.billing_day)
            except ValueError:
                # Handle months with fewer days
                from calendar import monthrange
                last_day = monthrange(billing_date.year, billing_date.month)[1]
                billing_date = billing_date.replace(day=min(self.billing_day, last_day))
        
        return billing_date
    
    def calculate_prorate(self, new_plan=None, change_date=None):
        """Calculate prorate amount for plan changes"""
        if not self.prorate_enabled:
            return 0
        
        change_date = change_date or date.today()
        days_remaining = (self.end_date - change_date).days
        total_days = (self.end_date - self.start_date).days
        
        if days_remaining <= 0:
            return 0
        
        current_daily_rate = self.actual_price / total_days
        
        if new_plan:
            new_daily_rate = new_plan.total / total_days
            # Calculate difference for remaining days
            return (new_daily_rate - current_daily_rate) * days_remaining
        else:
            # Calculate credit for remaining days
            return current_daily_rate * days_remaining
    
    def renew(self):
        """Renew subscription for next period"""
        if not self.auto_renew:
            return False
        
        # Calculate new dates
        self.start_date = self.end_date
        self.end_date = self.start_date + self.plan.get_relativedelta()
        self.status = SubscriptionStatus.ACTIVE
        
        # Generate new payment
        from .payment import Payment, PaymentStatus
        payment = Payment(
            subscription_id=self.id,
            client_id=self.client_id,
            amount=self.actual_price,
            due_date=self.next_billing_date,
            status=PaymentStatus.PENDING
        )
        
        return payment
    
    def change_status(self, new_status, reason=None):
        """Change subscription status with history tracking"""
        import json
        
        # Update status history
        history = json.loads(self.status_history or "[]")
        history.append({
            "from": self.status.value,
            "to": new_status.value,
            "date": datetime.utcnow().isoformat(),
            "reason": reason
        })
        self.status_history = json.dumps(history)
        
        # Update status
        self.status = new_status
        
        if new_status == SubscriptionStatus.CANCELLED:
            self.cancelled_at = datetime.utcnow()
            self.cancellation_reason = reason
    
    def validate(self):
        """Validate subscription data"""
        errors = []
        
        if not self.client_id:
            errors.append("Cliente es requerido")
        
        if not self.plan_id:
            errors.append("Plan es requerido")
        
        if not self.start_date:
            errors.append("Fecha de inicio es requerida")
        
        if self.end_date and self.start_date > self.end_date:
            errors.append("Fecha de fin debe ser posterior a fecha de inicio")
        
        if self.billing_day and (self.billing_day < 1 or self.billing_day > 31):
            errors.append("Día de facturación debe estar entre 1 y 31")
        
        if self.discount_percentage and (self.discount_percentage < 0 or self.discount_percentage > 100):
            errors.append("Descuento debe estar entre 0 y 100%")
        
        return errors
