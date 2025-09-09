#!/usr/bin/env python3
"""
Add some paid payments for testing
"""
from models.base import SessionLocal, init_db
from models.payment import Payment, PaymentStatus, PaymentMethod, BankAccount
from models.client import Client
from models.subscription import Subscription
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_paid_payments():
    """Add paid payments for testing"""
    db = SessionLocal()
    
    try:
        # Get existing data
        clients = db.query(Client).all()
        if not clients:
            logger.error("No clients found. Run test_app.py first")
            return
            
        subscriptions = db.query(Subscription).all()
        if not subscriptions:
            logger.error("No subscriptions found. Run test_app.py first")
            return
            
        # Get payment method and bank account
        payment_method = db.query(PaymentMethod).first()
        bank_account = db.query(BankAccount).first()
        
        logger.info("Creating paid payments...")
        
        # Create some paid payments
        today = date.today()
        paid_payments = []
        
        # Add first paid payment
        paid_payments.append(Payment(
            subscription_id=subscriptions[0].id,
            client_id=subscriptions[0].client_id,
            amount=295.00,
            due_date=today - relativedelta(months=1),
            payment_date=today - relativedelta(months=1, days=-2),
            status=PaymentStatus.PAID,
            reference="OP-2024001",
            payment_method_id=payment_method.id if payment_method else None,
            bank_account_id=bank_account.id if bank_account else None,
            notes="Pago del mes anterior"
        ))
        
        # Add second paid payment if we have enough subscriptions
        if len(subscriptions) > 1:
            paid_payments.append(Payment(
                subscription_id=subscriptions[-1].id,
                client_id=subscriptions[-1].client_id,
                amount=500.00,
                due_date=today - relativedelta(days=20),
                payment_date=today - relativedelta(days=18),
                status=PaymentStatus.PAID,
                reference="OP-2024002",
                payment_method_id=payment_method.id if payment_method else None,
                bank_account_id=bank_account.id if bank_account else None,
                notes="Pago adelantado"
            ))
        
        # Add third paid payment
        paid_payments.append(Payment(
            subscription_id=subscriptions[0].id,
            client_id=subscriptions[0].client_id,
            amount=295.00,
            due_date=today - relativedelta(months=2),
            payment_date=today - relativedelta(months=2, days=-5),
            status=PaymentStatus.PAID,
            reference="OP-2024003",
            payment_method_id=payment_method.id if payment_method else None,
            bank_account_id=bank_account.id if bank_account else None,
            invoiced=True,
            document_number="F001-000123"
        ))
        
        for payment in paid_payments:
            db.add(payment)
        db.commit()
        
        logger.info(f"Added {len(paid_payments)} paid payments successfully!")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error adding paid payments: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
    add_paid_payments()
    print("\n✅ Paid payments added successfully!")
    print("\nNow you can see both pending and paid payments in the application")
