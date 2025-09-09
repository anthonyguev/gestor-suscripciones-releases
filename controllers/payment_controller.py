"""
Payment Controller
"""
from models.base import SessionLocal
from models.payment import Payment, PaymentStatus, PaymentMethod, BankAccount
from models.client import Client
from models.subscription import Subscription, SubscriptionStatus
import json
import shutil
import os
import logging
from pathlib import Path
from datetime import date, datetime
from config.settings import RESOURCES_DIR

logger = logging.getLogger(__name__)

class PaymentController:
    """Controller for payment operations"""
    
    def __init__(self):
        self.db = SessionLocal()
        
    def get_all_payments(self):
        """Get all payments"""
        try:
            return self.db.query(Payment).all()
        except Exception as e:
            logger.error(f"Error getting payments: {e}")
            raise
            
    def get_payment_by_id(self, payment_id):
        """Get payment by ID"""
        try:
            return self.db.query(Payment).filter(Payment.id == payment_id).first()
        except Exception as e:
            logger.error(f"Error getting payment {payment_id}: {e}")
            raise
            
    def get_payments_by_status(self, status):
        """Get payments by status"""
        try:
            # Get payments by exact status
            payments = self.db.query(Payment).filter(Payment.status == status).all()
            
            # Remove duplicates based on subscription_id and due_date
            seen = set()
            unique_payments = []
            for payment in payments:
                key = (payment.subscription_id, payment.due_date)
                if key not in seen:
                    seen.add(key)
                    unique_payments.append(payment)
                else:
                    # Delete duplicate payment from database
                    logger.warning(f"Found duplicate payment {payment.id} for subscription {payment.subscription_id} on {payment.due_date}")
                    self.db.delete(payment)
                    self.db.commit()
            
            return unique_payments
        except Exception as e:
            logger.error(f"Error getting payments by status {status}: {e}")
            raise
            
    def get_payments_by_client(self, client_id):
        """Get payments by client"""
        try:
            return self.db.query(Payment).filter(Payment.client_id == client_id).all()
        except Exception as e:
            logger.error(f"Error getting payments for client {client_id}: {e}")
            raise
            
    def get_payments_by_subscription(self, subscription_id):
        """Get payments by subscription"""
        try:
            return self.db.query(Payment).filter(
                Payment.subscription_id == subscription_id
            ).all()
        except Exception as e:
            logger.error(f"Error getting payments for subscription {subscription_id}: {e}")
            raise
            
    def get_overdue_payments(self):
        """Get overdue payments"""
        try:
            return self.db.query(Payment).filter(
                Payment.status == PaymentStatus.PENDING,
                Payment.due_date < date.today()
            ).all()
        except Exception as e:
            logger.error(f"Error getting overdue payments: {e}")
            raise
            
    def create_payment(self, payment_data):
        """Create new payment"""
        try:
            payment = Payment(**payment_data)
            
            # Validate
            errors = payment.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.add(payment)
            self.db.commit()
            self.db.refresh(payment)
            
            # Log action
            self._log_action('CREATE', 'payment', payment.id, None, payment_data)
            
            logger.info(f"Payment for client {payment.client_id} created successfully")
            return payment
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating payment: {e}")
            raise
            
    def update_payment(self, payment_id, payment_data):
        """Update payment"""
        try:
            payment = self.get_payment_by_id(payment_id)
            if not payment:
                raise ValueError(f"Pago {payment_id} no encontrado")
            
            # Save old values for audit
            old_values = {
                'amount': payment.amount,
                'due_date': payment.due_date.isoformat(),
                'status': payment.status.value
            }
            
            # Update fields
            for key, value in payment_data.items():
                if hasattr(payment, key):
                    setattr(payment, key, value)
            
            # Validate
            errors = payment.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.commit()
            
            # Log action
            self._log_action('UPDATE', 'payment', payment_id, old_values, payment_data)
            
            logger.info(f"Payment {payment_id} updated successfully")
            return payment
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating payment {payment_id}: {e}")
            raise
            
    def delete_payment(self, payment_id):
        """Delete payment"""
        try:
            payment = self.get_payment_by_id(payment_id)
            if not payment:
                raise ValueError(f"Pago {payment_id} no encontrado")
            
            # Save data for audit
            old_values = {
                'client_id': payment.client_id,
                'amount': payment.amount
            }
            
            # Delete voucher if exists
            if payment.voucher_path and os.path.exists(payment.voucher_path):
                os.remove(payment.voucher_path)
            
            # Delete document if exists
            if payment.document_path and os.path.exists(payment.document_path):
                os.remove(payment.document_path)
            
            self.db.delete(payment)
            self.db.commit()
            
            # Log action
            self._log_action('DELETE', 'payment', payment_id, old_values, None)
            
            logger.info(f"Payment {payment_id} deleted successfully")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting payment {payment_id}: {e}")
            raise
            
    def register_payment(self, payment_id, payment_data):
        """Register payment as paid"""
        try:
            payment = self.db.query(Payment).filter(Payment.id == payment_id).first()
            if not payment:
                raise ValueError("Payment not found")
                
            # Update payment fields
            payment.payment_date = payment_data.get('payment_date', date.today())
            payment.payment_method_id = payment_data.get('payment_method_id')
            payment.bank_account_id = payment_data.get('bank_account_id')
            payment.reference = payment_data.get('reference')
            payment.notes = payment_data.get('notes')
            payment.status = PaymentStatus.PAID
            
            # Save voucher if provided
            if payment_data.get('voucher_path'):
                payment.voucher_path = self._save_voucher(
                    payment_data['voucher_path'],
                    payment_id
                )
            
            self.db.commit()
            
            # Update subscription status if needed
            if payment.subscription:
                subscription = payment.subscription
                today = date.today()
                
                # If subscription was expired and payment brings it current, reactivate
                if subscription.status == SubscriptionStatus.EXPIRED:
                    if subscription.end_date >= today:
                        subscription.status = SubscriptionStatus.ACTIVE
                        logger.info(f"Reactivated subscription {subscription.id} after payment")
                
                # Update last payment date
                subscription.last_payment_date = payment.payment_date
                subscription.last_payment_amount = payment.amount
                
                # Use the payment generator for proper handling
                from .payment_generator import PaymentGenerator
                generator = PaymentGenerator()
                generator.update_subscription_after_payment(payment)
                
                self.db.commit()
            
            # Log action
            self._log_action("REGISTER", "Payment", payment_id, 
                {"status": "PENDING"}, {"status": "PAID"})
            
            return payment
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error registering payment {payment_id}: {e}")
            raise
            
    def generate_invoice(self, payment_id):
        """Generate invoice for payment using Qobo web automation"""
        try:
            payment = self.get_payment_by_id(payment_id)
            if not payment:
                raise ValueError(f"Pago {payment_id} no encontrado")
            
            if payment.status != PaymentStatus.PAID:
                raise ValueError("Solo se pueden facturar pagos realizados")
            
            # Usar el servicio de facturación automática de Qobo
            try:
                from services.qobo_invoicing import generate_qobo_invoice
                success = generate_qobo_invoice(payment)
                
                if success:
                    # Marcar como facturado en la base de datos
                    payment.invoiced = True
                    payment.invoice_date = datetime.now().date()
                    self.db.commit()
                    
                    # Log action
                    self._log_action('INVOICE', 'payment', payment_id, None, 
                                   {'method': 'qobo_web', 'invoice_date': payment.invoice_date})
                    
                    logger.info(f"Qobo invoice process initiated for payment {payment_id}")
                    return "Proceso de facturación iniciado en Qobo. Complete los campos faltantes en el navegador."
                else:
                    raise Exception("Error en el proceso de facturación automática")
                    
            except ImportError:
                # Fallback al método original si no está disponible Playwright
                logger.warning("Playwright no disponible, usando método de facturación local")
                invoice_path = payment.generate_invoice()
                self.db.commit()
                
                # Log action
                self._log_action('INVOICE', 'payment', payment_id, None, 
                               {'document_number': payment.document_number})
                
                logger.info(f"Local invoice generated for payment {payment_id}")
                return invoice_path
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error generating invoice: {e}")
            raise
            
    def generate_receipt(self, payment_id):
        """Generate receipt for payment using Qobo web automation"""
        try:
            payment = self.get_payment_by_id(payment_id)
            if not payment:
                raise ValueError(f"Pago {payment_id} no encontrado")
            
            if payment.status != PaymentStatus.PAID:
                raise ValueError("Solo se pueden boletear pagos realizados")
            
            # Usar el servicio de facturación automática de Qobo para boletas
            try:
                from services.qobo_invoicing import generate_qobo_receipt
                success = generate_qobo_receipt(payment)
                
                if success:
                    # Marcar como boleteado en la base de datos
                    payment.receipted = True
                    payment.receipt_date = datetime.now().date()
                    self.db.commit()
                    
                    # Log action
                    self._log_action('RECEIPT', 'payment', payment_id, None, 
                                   {'method': 'qobo_web', 'receipt_date': payment.receipt_date})
                    
                    logger.info(f"Qobo receipt process initiated for payment {payment_id}")
                    return "Proceso de boleteo iniciado en Qobo. Complete los campos faltantes en el navegador."
                else:
                    raise Exception("Error en el proceso de boleteo automático")
                    
            except ImportError:
                # Fallback al método original si no está disponible Playwright
                logger.warning("Playwright no disponible, usando método de boleteo local")
                receipt_path = payment.generate_receipt()
                self.db.commit()
                
                # Log action
                self._log_action('RECEIPT', 'payment', payment_id, None, 
                               {'document_number': payment.document_number})
                
                logger.info(f"Local receipt generated for payment {payment_id}")
                return receipt_path
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error generating receipt: {e}")
            raise
            
    def attach_document(self, payment_id, document_path):
        """Attach document to payment"""
        try:
            payment = self.get_payment_by_id(payment_id)
            if not payment:
                raise ValueError(f"Pago {payment_id} no encontrado")
            
            # Save document
            saved_path = self._save_document(document_path, payment_id)
            
            # Update payment
            payment.document_path = saved_path
            payment.invoiced = True
            
            self.db.commit()
            
            logger.info(f"Document attached to payment {payment_id}")
            return payment
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error attaching document: {e}")
            raise
            
    def get_payment_methods(self):
        """Get all payment methods"""
        try:
            return self.db.query(PaymentMethod).filter(
                PaymentMethod.is_active == True
            ).all()
        except Exception as e:
            logger.error(f"Error getting payment methods: {e}")
            raise
            
    def get_bank_accounts(self):
        """Get all bank accounts"""
        try:
            return self.db.query(BankAccount).filter(
                BankAccount.is_active == True
            ).all()
        except Exception as e:
            logger.error(f"Error getting bank accounts: {e}")
            raise
            
    def check_overdue_payments(self):
        """Check and update overdue payments"""
        try:
            overdue = self.db.query(Payment).filter(
                Payment.status == PaymentStatus.PENDING,
                Payment.due_date < date.today()
            ).all()
            
            for payment in overdue:
                payment.status = PaymentStatus.OVERDUE
                
            self.db.commit()
            
            logger.info(f"Updated {len(overdue)} overdue payments")
            return overdue
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error checking overdue payments: {e}")
            raise
            
    def update_payment_statuses(self):
        """Update payment statuses based on current date"""
        try:
            today = date.today()
            
            # Find pending payments that should be overdue
            pending_payments = self.db.query(Payment).filter(
                Payment.status == PaymentStatus.PENDING,
                Payment.due_date < today
            ).all()
            
            updated_count = 0
            for payment in pending_payments:
                payment.status = PaymentStatus.OVERDUE
                updated_count += 1
                logger.info(f"Updated payment {payment.id} to OVERDUE (due: {payment.due_date})")
            
            if updated_count > 0:
                self.db.commit()
                logger.info(f"Updated {updated_count} payments to OVERDUE status")
            
            return updated_count
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating payment statuses: {e}")
            raise
            
    def _save_voucher(self, source_path, payment_id):
        """Save voucher file to resources directory"""
        try:
            # Create vouchers directory
            vouchers_dir = RESOURCES_DIR / "vouchers"
            vouchers_dir.mkdir(exist_ok=True)
            
            # Get file extension
            ext = Path(source_path).suffix
            
            # Create destination path
            dest_filename = f"payment_{payment_id}_voucher{ext}"
            dest_path = vouchers_dir / dest_filename
            
            # Copy file
            shutil.copy2(source_path, dest_path)
            
            return str(dest_path)
            
        except Exception as e:
            logger.error(f"Error saving voucher: {e}")
            raise
            
    def _save_document(self, source_path, payment_id):
        """Save document file to resources directory"""
        try:
            # Create documents directory
            documents_dir = RESOURCES_DIR / "documents"
            documents_dir.mkdir(exist_ok=True)
            
            # Get file extension
            ext = Path(source_path).suffix
            
            # Create destination path
            dest_filename = f"payment_{payment_id}_document{ext}"
            dest_path = documents_dir / dest_filename
            
            # Copy file
            shutil.copy2(source_path, dest_path)
            
            return str(dest_path)
            
        except Exception as e:
            logger.error(f"Error saving document: {e}")
            raise
            
    def _log_action(self, action, entity_type, entity_id, old_values, new_values):
        """Log action to audit trail"""
        try:
            # For now, just log to logger since AuditLog model doesn't exist
            logger.info(f"Audit: {action} on {entity_type} {entity_id}")
        except Exception as e:
            logger.error(f"Error logging action: {e}")
            
    def __del__(self):
        """Close database session"""
        if hasattr(self, 'db'):
            self.db.close()
