#!/usr/bin/env python3
"""
Script to clean duplicate payments from database
"""
from models.base import SessionLocal, engine
from models.payment import Payment, PaymentStatus
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def clean_duplicates():
    """Remove duplicate payments keeping only one per subscription/date"""
    db = SessionLocal()
    
    try:
        # Find and remove duplicates
        logger.info("Searching for duplicate payments...")
        
        # Get all payments
        payments = db.query(Payment).all()
        
        seen = {}
        duplicates_removed = 0
        
        for payment in payments:
            key = (payment.subscription_id, payment.due_date, payment.status)
            
            if key in seen:
                # This is a duplicate
                logger.warning(f"Removing duplicate payment {payment.id} for subscription {payment.subscription_id} on {payment.due_date}")
                db.delete(payment)
                duplicates_removed += 1
            else:
                seen[key] = payment.id
        
        db.commit()
        logger.info(f"Removed {duplicates_removed} duplicate payments")
        
        # Also remove orphaned payments (no subscription)
        orphaned = db.execute(text("""
            SELECT COUNT(*) FROM payments 
            WHERE subscription_id NOT IN (SELECT id FROM subscriptions)
        """)).scalar()
        
        if orphaned > 0:
            db.execute(text("""
                DELETE FROM payments 
                WHERE subscription_id NOT IN (SELECT id FROM subscriptions)
            """))
            db.commit()
            logger.info(f"Removed {orphaned} orphaned payments")
        
        logger.info("✅ Database cleaned successfully")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error cleaning duplicates: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    clean_duplicates()
