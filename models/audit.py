"""
Audit Log Model for tracking system activities
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True)
    
    # User who performed the action
    user_id = Column(Integer, ForeignKey('users.id'))
    
    # Action details
    action = Column(String(100), nullable=False)  # CREATE, UPDATE, DELETE, LOGIN, etc.
    entity_type = Column(String(50))  # client, subscription, payment, etc.
    entity_id = Column(Integer)  # ID of the affected entity
    
    # Changes
    old_values = Column(Text)  # JSON string of old values
    new_values = Column(Text)  # JSON string of new values
    
    # Additional info
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog {self.action} on {self.entity_type} by user {self.user_id}>"
