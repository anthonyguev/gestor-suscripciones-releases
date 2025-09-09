"""
Payment Generator Service
Handles automatic payment generation based on subscription configuration
"""
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
from models.payment import Payment, PaymentStatus
from models.subscription import Subscription, SubscriptionStatus, BillingType
from models.base import SessionLocal
import logging

logger = logging.getLogger(__name__)

class PaymentGenerator:
    """Service to generate payments based on subscription configuration"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def should_generate_payment(self, subscription):
        """Check if a payment should be generated for this subscription"""
        if subscription.status != SubscriptionStatus.ACTIVE:
            return False
        
        if not subscription.auto_renew:
            return False
        
        # Calculate when payment should be generated
        today = date.today()
        
        if subscription.billing_type == BillingType.BEFORE_PERIOD:
            # Generate payment X days before period ends
            generate_date = subscription.end_date - relativedelta(days=subscription.days_before_invoice)
        elif subscription.billing_type == BillingType.AFTER_PERIOD:
            # Generate payment X days after period starts
            generate_date = subscription.end_date + relativedelta(days=1)
        else:  # DURING_PERIOD
            # Generate payment X days after period starts
            generate_date = subscription.start_date + relativedelta(days=subscription.days_before_invoice)
        
        # Check if we should generate payment today
        return today >= generate_date
    
    def get_next_payment_due_date(self, subscription):
        """Calculate the due date for the next payment"""
        if subscription.billing_type == BillingType.BEFORE_PERIOD:
            # Due date is the start of next period
            return subscription.end_date + relativedelta(days=1)
        elif subscription.billing_type == BillingType.AFTER_PERIOD:
            # Due date is X days after period ends
            return subscription.end_date + relativedelta(days=subscription.days_before_invoice)
        else:  # DURING_PERIOD
            # Due date is during the current period
            return subscription.start_date + relativedelta(days=subscription.days_before_invoice)
    
    def generate_payment_for_subscription(self, subscription):
        """Generate a payment for the given subscription"""
        try:
            # Check if payment should be generated
            if not self.should_generate_payment(subscription):
                return None
            
            # Calculate due date
            due_date = self.get_next_payment_due_date(subscription)
            
            # Check if payment already exists for this period
            existing_payment = self.db.query(Payment).filter(
                Payment.subscription_id == subscription.id,
                Payment.due_date == due_date
            ).first()
            
            if existing_payment:
                logger.info(f"Payment already exists for subscription {subscription.id} with due date {due_date}")
                return None
            
            # Create new payment
            payment = Payment(
                subscription_id=subscription.id,
                client_id=subscription.client_id,
                amount=subscription.actual_price,
                due_date=due_date,
                status=PaymentStatus.PENDING,
                notes=f"Pago generado automáticamente - {subscription.billing_type.value}"
            )
            
            self.db.add(payment)
            self.db.commit()
            self.db.refresh(payment)
            
            logger.info(f"Generated payment for subscription {subscription.id}: Due date {due_date}")
            return payment
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error generating payment for subscription {subscription.id}: {e}")
            raise
    
    def generate_all_pending_payments(self):
        """Generate payments for all active subscriptions that need them"""
        try:
            # Get all subscriptions with auto-renew enabled
            subscriptions = self.db.query(Subscription).filter(
                Subscription.auto_renew == True
            ).all()
            
            generated_payments = []
            today = date.today()
            
            for subscription in subscriptions:
                # Generate payments for expired subscriptions that need renewal
                if subscription.end_date < today:
                    # Check if payment already exists for next period
                    next_period_start = subscription.end_date + relativedelta(days=1)
                    existing_payment = self.db.query(Payment).filter(
                        Payment.subscription_id == subscription.id,
                        Payment.due_date >= next_period_start
                    ).first()
                    
                    if not existing_payment:
                        # Create payment for the overdue period
                        payment = Payment(
                            subscription_id=subscription.id,
                            client_id=subscription.client_id,
                            amount=subscription.actual_price,
                            due_date=next_period_start,
                            status=PaymentStatus.OVERDUE,
                            notes=f"Pago vencido - Período: {next_period_start.strftime('%d/%m/%Y')}"
                        )
                        
                        self.db.add(payment)
                        self.db.commit()
                        self.db.refresh(payment)
                        generated_payments.append(payment)
                        logger.info(f"Generated overdue payment for subscription {subscription.id}")
                
                # Also generate regular payments based on configuration
                payment = self.generate_payment_for_subscription(subscription)
                if payment:
                    generated_payments.append(payment)
            
            logger.info(f"Generated {len(generated_payments)} payments")
            return generated_payments
            
        except Exception as e:
            logger.error(f"Error generating pending payments: {e}")
            raise
    
    def generate_next_payment_for_subscription(self, subscription):
        """Generate the next payment for a subscription based on its configuration"""
        try:
            if not subscription.auto_renew:
                return None
            
            today = date.today()
            
            # Calculate when the next payment should be generated
            if subscription.billing_type == BillingType.BEFORE_PERIOD:
                # For next period, payment should be X days before next period starts
                next_period_start = subscription.end_date + relativedelta(days=1)
                payment_due_date = next_period_start
                generate_on_date = next_period_start - relativedelta(days=subscription.days_before_invoice)
            elif subscription.billing_type == BillingType.AFTER_PERIOD:
                # Payment X days after period ends
                payment_due_date = subscription.end_date + relativedelta(days=subscription.days_before_invoice)
                generate_on_date = subscription.end_date + relativedelta(days=1)
            else:  # DURING_PERIOD
                # Payment during the period
                next_period_start = subscription.end_date + relativedelta(days=1)
                payment_due_date = next_period_start + relativedelta(days=subscription.days_before_invoice)
                generate_on_date = next_period_start
            
            # Check if we should generate the payment now
            if today >= generate_on_date:
                # Check if payment already exists
                existing_payment = self.db.query(Payment).filter(
                    Payment.subscription_id == subscription.id,
                    Payment.due_date >= subscription.end_date
                ).first()
                
                if not existing_payment:
                    # Create new payment for next period
                    payment = Payment(
                        subscription_id=subscription.id,
                        client_id=subscription.client_id,
                        amount=subscription.actual_price,
                        due_date=payment_due_date,
                        status=PaymentStatus.PENDING,
                        notes=f"Renovación automática - Período siguiente"
                    )
                    
                    self.db.add(payment)
                    self.db.commit()
                    self.db.refresh(payment)
                    
                    logger.info(f"Generated next payment for subscription {subscription.id}: Due date {payment_due_date}")
                    return payment
                else:
                    logger.info(f"Payment already exists for subscription {subscription.id} next period")
            else:
                logger.info(f"Too early to generate payment for subscription {subscription.id}. Generate on {generate_on_date}, today is {today}")
            
            return None
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error generating next payment: {e}")
            raise
    
    def update_subscription_after_payment(self, payment):
        """Update subscription dates after a payment is completed"""
        try:
            subscription = payment.subscription
            
            if not subscription.auto_renew:
                return
            
            # Update last payment info
            subscription.last_payment_date = payment.payment_date
            subscription.last_payment_amount = payment.amount
            
            # Check if we need to extend the subscription period
            today = date.today()
            if subscription.end_date <= today:
                # Subscription has expired, extend it
                new_start = subscription.end_date + relativedelta(days=1)
                new_end = new_start + subscription.plan.get_relativedelta() - relativedelta(days=1)
                
                subscription.start_date = new_start
                subscription.end_date = new_end
                subscription.status = SubscriptionStatus.ACTIVE
                
                logger.info(f"Extended subscription {subscription.id}: {new_start} to {new_end}")
            
            self.db.commit()
            
            # Always try to generate the next payment
            self.generate_next_payment_for_subscription(subscription)
                
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating subscription after payment: {e}")
            raise
    
    def __del__(self):
        """Close database session"""
        if hasattr(self, 'db'):
            self.db.close()
