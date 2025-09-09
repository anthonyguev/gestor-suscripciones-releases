"""
Plan Model
"""
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base
import enum

class DurationUnit(enum.Enum):
    DAYS = "days"
    WEEKS = "weeks"
    MONTHS = "months"
    YEARS = "years"

class Plan(Base):
    __tablename__ = 'plans'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False, unique=True)
    description = Column(Text)
    
    # Financial fields
    subtotal = Column(Float, nullable=False)  # Base amount
    includes_igv = Column(Boolean, default=False)  # If True, subtotal already includes IGV
    igv_percentage = Column(Float, default=18.0)
    total = Column(Float, nullable=False)  # Calculated total
    
    # Duration configuration
    duration_quantity = Column(Integer, nullable=False)  # Number (1, 2, 3, etc.)
    duration_unit = Column(Enum(DurationUnit), nullable=False)  # days/weeks/months/years
    
    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="plan")
    
    def __repr__(self):
        return f"<Plan {self.name}>"
    
    def calculate_total(self):
        """Calculate total based on subtotal and IGV settings"""
        if self.includes_igv:
            # Subtotal already includes IGV
            self.total = self.subtotal
        else:
            # Add IGV to subtotal
            igv_amount = self.subtotal * (self.igv_percentage / 100)
            self.total = self.subtotal + igv_amount
        return self.total
    
    def get_duration_in_days(self):
        """Convert duration to days for calculations"""
        from dateutil.relativedelta import relativedelta
        
        if self.duration_unit == DurationUnit.DAYS:
            return self.duration_quantity
        elif self.duration_unit == DurationUnit.WEEKS:
            return self.duration_quantity * 7
        elif self.duration_unit == DurationUnit.MONTHS:
            # This is approximate, actual calculation uses relativedelta
            return self.duration_quantity * 30
        elif self.duration_unit == DurationUnit.YEARS:
            return self.duration_quantity * 365
    
    def get_relativedelta(self):
        """Get relativedelta object for accurate date calculations"""
        from dateutil.relativedelta import relativedelta
        
        if self.duration_unit == DurationUnit.DAYS:
            return relativedelta(days=self.duration_quantity)
        elif self.duration_unit == DurationUnit.WEEKS:
            return relativedelta(weeks=self.duration_quantity)
        elif self.duration_unit == DurationUnit.MONTHS:
            return relativedelta(months=self.duration_quantity)
        elif self.duration_unit == DurationUnit.YEARS:
            return relativedelta(years=self.duration_quantity)
    
    @property
    def duration_months(self):
        """Compatibility property for duration in months"""
        if self.duration_unit == DurationUnit.MONTHS:
            return self.duration_quantity
        elif self.duration_unit == DurationUnit.YEARS:
            return self.duration_quantity * 12
        elif self.duration_unit == DurationUnit.WEEKS:
            return self.duration_quantity / 4  # Approximate
        elif self.duration_unit == DurationUnit.DAYS:
            return self.duration_quantity / 30  # Approximate
        return 1  # Default to 1 month
    
    def validate(self):
        """Validate plan data"""
        errors = []
        
        if not self.name:
            errors.append("Nombre del plan es requerido")
        
        if self.subtotal <= 0:
            errors.append("El subtotal debe ser mayor que 0")
        
        if self.duration_quantity <= 0:
            errors.append("La duración debe ser mayor que 0")
        
        if self.igv_percentage < 0:
            errors.append("El IGV no puede ser negativo")
        
        return errors
