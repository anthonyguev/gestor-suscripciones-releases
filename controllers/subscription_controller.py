"""
Subscription Controller
"""
from models.base import SessionLocal
from models.subscription import Subscription, SubscriptionStatus, BillingType
from models.payment import Payment, PaymentStatus
from models.audit import AuditLog
from datetime import date, datetime
import logging
import json

logger = logging.getLogger(__name__)

class SubscriptionController:
    """Controller for subscription operations"""
    
    def __init__(self):
        self.db = SessionLocal()
        
    def get_all_subscriptions(self):
        """Get all subscriptions"""
        try:
            return self.db.query(Subscription).all()
        except Exception as e:
            logger.error(f"Error getting subscriptions: {e}")
            raise
    
    def get_active_subscriptions(self):
        """Get active subscriptions"""
        try:
            return self.db.query(Subscription).filter(
                Subscription.status == SubscriptionStatus.ACTIVE
            ).all()
        except Exception as e:
            logger.error(f"Error getting active subscriptions: {e}")
            raise
            
    def get_subscription_by_id(self, subscription_id):
        """Get subscription by ID"""
        try:
            return self.db.query(Subscription).filter(
                Subscription.id == subscription_id
            ).first()
        except Exception as e:
            logger.error(f"Error getting subscription {subscription_id}: {e}")
            raise
            
    def get_subscriptions_by_status(self, status):
        """Get subscriptions by status"""
        try:
            return self.db.query(Subscription).filter(
                Subscription.status == status
            ).all()
        except Exception as e:
            logger.error(f"Error getting subscriptions by status {status}: {e}")
            raise
            
    def get_subscriptions_by_client(self, client_id):
        """Get subscriptions by client"""
        try:
            return self.db.query(Subscription).filter(
                Subscription.client_id == client_id
            ).all()
        except Exception as e:
            logger.error(f"Error getting subscriptions for client {client_id}: {e}")
            raise
            
    def get_expiring_subscriptions(self, days=30):
        """Get subscriptions expiring in the next N days"""
        try:
            from datetime import timedelta
            expiry_date = date.today() + timedelta(days=days)
            
            return self.db.query(Subscription).filter(
                Subscription.status == SubscriptionStatus.ACTIVE,
                Subscription.end_date <= expiry_date
            ).all()
        except Exception as e:
            logger.error(f"Error getting expiring subscriptions: {e}")
            raise
            
    def create_subscription(self, subscription_data):
        """Create a new subscription"""
        try:
            subscription = Subscription(**subscription_data)
            errors = subscription.validate()
            if errors:
                raise ValueError(", ".join(errors))
                
            self.db.add(subscription)
            self.db.commit()
            self.db.refresh(subscription)
            
            # Check if payment already exists for this period to avoid duplicates
            existing_payment = self.db.query(Payment).filter(
                Payment.subscription_id == subscription.id,
                Payment.due_date == subscription.start_date,
                Payment.status != PaymentStatus.PAID  # Don't count paid payments as duplicates
            ).first()
            
            if not existing_payment:
                # Generate initial payment only if it doesn't exist
                payment = self._generate_initial_payment(subscription)
                if payment:
                    self.db.add(payment)
                    self.db.commit()
                    logger.info(f"Generated initial payment for subscription {subscription.id}")
            else:
                logger.info(f"Payment already exists for subscription {subscription.id}, skipping creation")
            
            # Log action
            self._log_action("CREATE", "Subscription", subscription.id, None, subscription_data)
            
            return subscription
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating subscription: {e}")
            raise
            
    def update_subscription(self, subscription_id, subscription_data):
        """Update subscription"""
        try:
            subscription = self.get_subscription_by_id(subscription_id)
            if not subscription:
                raise ValueError(f"Suscripción {subscription_id} no encontrada")
            
            # Save old values for audit
            old_values = {
                'client_id': subscription.client_id,
                'plan_id': subscription.plan_id,
                'start_date': subscription.start_date.isoformat(),
                'end_date': subscription.end_date.isoformat(),
                'status': subscription.status.value
            }
            
            # Update fields
            for key, value in subscription_data.items():
                if hasattr(subscription, key):
                    setattr(subscription, key, value)
            
            # Validate
            errors = subscription.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.commit()
            
            # Log action
            self._log_action('UPDATE', 'subscription', subscription_id, old_values, subscription_data)
            
            logger.info(f"Subscription {subscription_id} updated successfully")
            return subscription
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating subscription {subscription_id}: {e}")
            raise
            
    def delete_subscription(self, subscription_id):
        """Delete subscription"""
        try:
            subscription = self.get_subscription_by_id(subscription_id)
            if not subscription:
                raise ValueError(f"Suscripción {subscription_id} no encontrada")
            
            # Save data for audit
            old_values = {
                'client_id': subscription.client_id,
                'plan_id': subscription.plan_id
            }
            
            self.db.delete(subscription)
            self.db.commit()
            
            # Log action
            self._log_action('DELETE', 'subscription', subscription_id, old_values, None)
            
            logger.info(f"Subscription {subscription_id} deleted successfully")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting subscription {subscription_id}: {e}")
            raise
            
    def change_subscription_status(self, subscription_id, new_status, reason=None):
        """Change subscription status"""
        try:
            subscription = self.get_subscription_by_id(subscription_id)
            if not subscription:
                raise ValueError(f"Suscripción {subscription_id} no encontrada")
            
            old_status = subscription.status
            subscription.change_status(new_status, reason)
            
            self.db.commit()
            
            # Log action
            self._log_action(
                'STATUS_CHANGE', 
                'subscription', 
                subscription_id, 
                {'status': old_status.value}, 
                {'status': new_status.value, 'reason': reason}
            )
            
            logger.info(f"Subscription {subscription_id} status changed to {new_status.value}")
            return subscription
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error changing subscription {subscription_id} status: {e}")
            raise
            
    def cancel_subscription(self, subscription_id, reason):
        """Cancel subscription"""
        try:
            return self.change_subscription_status(
                subscription_id, 
                SubscriptionStatus.CANCELLED, 
                reason
            )
        except Exception as e:
            logger.error(f"Error cancelling subscription {subscription_id}: {e}")
            raise
            
    def renew_subscription(self, subscription_id):
        """Renew subscription"""
        try:
            subscription = self.get_subscription_by_id(subscription_id)
            if not subscription:
                raise ValueError(f"Suscripción {subscription_id} no encontrada")
            
            payment = subscription.renew()
            
            if payment:
                self.db.add(payment)
                
            self.db.commit()
            
            # Log action
            self._log_action('RENEW', 'subscription', subscription_id, None, None)
            
            logger.info(f"Subscription {subscription_id} renewed successfully")
            return payment
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error renewing subscription {subscription_id}: {e}")
            raise
            
    def generate_payment(self, subscription_id):
        """Generate payment for subscription"""
        try:
            subscription = self.get_subscription_by_id(subscription_id)
            if not subscription:
                raise ValueError(f"Suscripción {subscription_id} no encontrada")
            
            # Check if payment already exists for this billing period
            next_billing = subscription.next_billing_date
            existing_payment = self.db.query(Payment).filter(
                Payment.subscription_id == subscription.id,
                Payment.due_date == next_billing,
                Payment.status != PaymentStatus.PAID  # Don't count paid as duplicate
            ).first()
            
            if existing_payment:
                logger.warning(f"Payment already exists for subscription {subscription_id} on date {next_billing}")
                return existing_payment
            
            payment = Payment(
                subscription_id=subscription.id,
                client_id=subscription.client_id,
                amount=subscription.actual_price,
                due_date=next_billing,
                status=PaymentStatus.PENDING
            )
            
            self.db.add(payment)
            self.db.commit()
            self.db.refresh(payment)
            
            logger.info(f"Payment generated for subscription {subscription_id}")
            return payment
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error generating payment: {e}")
            raise
            
    def change_plan(self, subscription_id, new_plan_id, apply_prorate=True):
        """Change subscription plan"""
        try:
            subscription = self.get_subscription_by_id(subscription_id)
            if not subscription:
                raise ValueError(f"Suscripción {subscription_id} no encontrada")
            
            from models.plan import Plan
            new_plan = self.db.query(Plan).filter(Plan.id == new_plan_id).first()
            if not new_plan:
                raise ValueError(f"Plan {new_plan_id} no encontrado")
            
            old_plan_id = subscription.plan_id
            prorate_amount = 0
            
            if apply_prorate and subscription.prorate_enabled:
                prorate_amount = subscription.calculate_prorate(new_plan)
                
                if prorate_amount != 0:
                    # Create adjustment payment
                    adjustment_payment = Payment(
                        subscription_id=subscription.id,
                        client_id=subscription.client_id,
                        amount=abs(prorate_amount),
                        due_date=date.today(),
                        status=PaymentStatus.PENDING if prorate_amount > 0 else PaymentStatus.PAID,
                        notes=f"Ajuste por cambio de plan: {subscription.plan.name} → {new_plan.name}"
                    )
                    self.db.add(adjustment_payment)
            
            # Update subscription
            subscription.plan_id = new_plan_id
            subscription.custom_price = None  # Reset custom price
            
            self.db.commit()
            
            # Log action
            self._log_action(
                'PLAN_CHANGE', 
                'subscription', 
                subscription_id, 
                {'plan_id': old_plan_id}, 
                {'plan_id': new_plan_id, 'prorate_amount': prorate_amount}
            )
            
            logger.info(f"Subscription {subscription_id} plan changed from {old_plan_id} to {new_plan_id}")
            
            return {
                'subscription': subscription,
                'prorate_amount': prorate_amount
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error changing plan: {e}")
            raise
            
    def check_expired_subscriptions(self):
        """Check and update expired subscriptions"""
        try:
            expired = self.db.query(Subscription).filter(
                Subscription.status == SubscriptionStatus.ACTIVE,
                Subscription.end_date < date.today()
            ).all()
            
            for subscription in expired:
                subscription.status = SubscriptionStatus.EXPIRED
                
            self.db.commit()
            
            logger.info(f"Updated {len(expired)} expired subscriptions")
            return expired
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error checking expired subscriptions: {e}")
            raise
            
    def _generate_initial_payment(self, subscription):
        """Generate initial payment for new subscription"""
        try:
            # Use start_date for initial payment, not next_billing_date
            payment = Payment(
                subscription_id=subscription.id,
                client_id=subscription.client_id,
                amount=subscription.actual_price,
                due_date=subscription.start_date,  # Initial payment due on start date
                status=PaymentStatus.PENDING,
                notes="Pago inicial de suscripción"
            )
            return payment
        except Exception as e:
            logger.error(f"Error generating initial payment: {e}")
            return None
            
    def _log_action(self, action, entity_type, entity_id, old_values, new_values):
        """Log action to audit trail"""
        try:
            log = AuditLog(
                user_id=1,  # TODO: Get from current user session
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                old_values=json.dumps(old_values, default=str) if old_values else None,
                new_values=json.dumps(new_values, default=str) if new_values else None
            )
            self.db.add(log)
            self.db.commit()
        except Exception as e:
            logger.error(f"Error logging action: {e}")
            
    def __del__(self):
        """Close database session"""
        if hasattr(self, 'db'):
            self.db.close()
