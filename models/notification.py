"""
Notification Model
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base
import enum

class NotificationType(enum.Enum):
    PAYMENT_REMINDER = "payment_reminder"
    SUBSCRIPTION_EXPIRY = "subscription_expiry"
    PAYMENT_OVERDUE = "payment_overdue"
    SUBSCRIPTION_RENEWED = "subscription_renewed"
    SYSTEM_ALERT = "system_alert"

class NotificationStatus(enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    READ = "read"
    FAILED = "failed"

class Notification(Base):
    __tablename__ = 'notifications'
    
    id = Column(Integer, primary_key=True)
    
    # Relations
    client_id = Column(Integer, ForeignKey('clients.id'))
    subscription_id = Column(Integer, ForeignKey('subscriptions.id'))
    payment_id = Column(Integer, ForeignKey('payments.id'))
    
    # Notification details
    notification_type = Column(Enum(NotificationType), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    
    # Status
    status = Column(Enum(NotificationStatus), default=NotificationStatus.PENDING)
    sent_at = Column(DateTime)
    read_at = Column(DateTime)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    scheduled_for = Column(DateTime)
    
    def __repr__(self):
        return f"<Notification {self.title}>"
    
    def mark_as_sent(self):
        """Mark notification as sent"""
        self.status = NotificationStatus.SENT
        self.sent_at = datetime.utcnow()
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.status = NotificationStatus.READ
        self.read_at = datetime.utcnow()
