#!/usr/bin/env python3
"""
Test script to verify application and add sample data
"""
import sys
from models.base import SessionLocal, init_db
from models.client import Client, DocumentType
from models.plan import Plan, DurationUnit
from models.subscription import Subscription, SubscriptionStatus
from models.payment import Payment, PaymentStatus
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_data():
    """Create sample data for testing"""
    db = SessionLocal()
    
    try:
        # Check if we already have data
        if db.query(Client).count() > 0:
            logger.info("Sample data already exists")
            return
            
        logger.info("Creating sample data...")
        
        # Create sample clients
        clients = [
            Client(
                document_type=DocumentType.RUC,
                document_number="20123456789",
                business_name="Empresa ABC S.A.C.",
                commercial_name="ABC Tech",
                email="contacto@abc.com",
                phone="999888777",
                address="Av. Principal 123",
                is_active=True
            ),
            Client(
                document_type=DocumentType.DNI,
                document_number="12345678",
                business_name="Juan Pérez",
                commercial_name="JP Consulting",
                email="juan@consulting.com",
                phone="987654321",
                address="Jr. Secundario 456",
                is_active=True
            ),
            Client(
                document_type=DocumentType.RUC,
                document_number="20987654321",
                business_name="Servicios XYZ E.I.R.L.",
                commercial_name="XYZ Services",
                email="info@xyz.com",
                phone="912345678",
                address="Calle Tercera 789",
                is_active=True
            )
        ]
        
        for client in clients:
            db.add(client)
        db.commit()
        
        # Create sample plans
        plans = [
            Plan(
                name="Plan Básico",
                description="Ideal para pequeños negocios",
                subtotal=100.00,
                includes_igv=False,
                igv_percentage=18.0,
                total=118.00,
                duration_quantity=1,
                duration_unit=DurationUnit.MONTHS,
                is_active=True
            ),
            Plan(
                name="Plan Profesional",
                description="Para empresas en crecimiento",
                subtotal=250.00,
                includes_igv=False,
                igv_percentage=18.0,
                total=295.00,
                duration_quantity=1,
                duration_unit=DurationUnit.MONTHS,
                is_active=True
            ),
            Plan(
                name="Plan Enterprise",
                description="Solución completa empresarial",
                subtotal=500.00,
                includes_igv=True,
                igv_percentage=18.0,
                total=500.00,
                duration_quantity=1,
                duration_unit=DurationUnit.MONTHS,
                is_active=True
            )
        ]
        
        for plan in plans:
            db.add(plan)
        db.commit()
        
        # Create sample subscriptions
        today = date.today()
        subscriptions = [
            Subscription(
                client_id=clients[0].id,
                plan_id=plans[1].id,
                start_date=today - relativedelta(days=15),
                end_date=today + relativedelta(days=15),
                actual_price=295.00,
                status=SubscriptionStatus.ACTIVE,
                auto_renew=True,
                billing_day=15
            ),
            Subscription(
                client_id=clients[1].id,
                plan_id=plans[0].id,
                start_date=today - relativedelta(months=1),
                end_date=today - relativedelta(days=5),
                actual_price=118.00,
                status=SubscriptionStatus.EXPIRED,
                auto_renew=False,
                billing_day=1
            ),
            Subscription(
                client_id=clients[2].id,
                plan_id=plans[2].id,
                start_date=today,
                end_date=today + relativedelta(months=1),
                actual_price=500.00,
                status=SubscriptionStatus.ACTIVE,
                auto_renew=True,
                billing_day=20
            )
        ]
        
        for sub in subscriptions:
            db.add(sub)
        db.commit()
        
        # Create sample payments
        payments = [
            Payment(
                subscription_id=subscriptions[0].id,
                client_id=clients[0].id,
                amount=295.00,
                due_date=today + relativedelta(days=5),
                status=PaymentStatus.PENDING
            ),
            Payment(
                subscription_id=subscriptions[1].id,
                client_id=clients[1].id,
                amount=118.00,
                due_date=today - relativedelta(days=5),
                status=PaymentStatus.OVERDUE
            ),
            Payment(
                subscription_id=subscriptions[2].id,
                client_id=clients[2].id,
                amount=500.00,
                due_date=today - relativedelta(days=10),
                payment_date=today - relativedelta(days=12),
                status=PaymentStatus.PAID,
                reference="OP-123456"
            ),
            Payment(
                subscription_id=subscriptions[0].id,
                client_id=clients[0].id,
                amount=295.00,
                due_date=today - relativedelta(months=1, days=-5),
                payment_date=today - relativedelta(months=1, days=-3),
                status=PaymentStatus.PAID,
                reference="OP-123455"
            )
        ]
        
        for payment in payments:
            db.add(payment)
        db.commit()
        
        logger.info("Sample data created successfully!")
        logger.info(f"- {len(clients)} clients")
        logger.info(f"- {len(plans)} plans")
        logger.info(f"- {len(subscriptions)} subscriptions")
        logger.info(f"- {len(payments)} payments")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating sample data: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
    create_sample_data()
    print("\n✅ Sample data created successfully!")
    print("\nYou can now run the application with:")
    print("  ./run.sh")
    print("\nLogin credentials:")
    print("  Username: admin")
    print("  Password: admin123")
