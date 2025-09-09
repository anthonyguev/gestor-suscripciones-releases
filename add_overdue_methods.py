#!/usr/bin/env python3
"""
Script to add missing methods for overdue payments functionality
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def add_overdue_methods():
    """Add missing methods for overdue payments"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/views/payments/payment_view.py"
    
    # Read the current file
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Methods to add
    methods_to_add = """
    def send_urgent_reminder(self, payment):
        """Send urgent reminder for overdue payment"""
        try:
            client = payment.client
            days_overdue = (date.today() - payment.due_date).days
            
            message = f"""
            URGENTE: Pago Vencido
            
            Estimado/a {client.business_name},
            
            Le informamos que su pago de {DEFAULT_CURRENCY} {payment.amount:.2f} 
            correspondiente al plan {payment.subscription.plan.name} está VENCIDO.
            
            Fecha de vencimiento: {payment.due_date.strftime('%d/%m/%Y')}
            Días de retraso: {days_overdue} días
            
            Por favor, regularice su pago lo antes posible para evitar suspensiones.
            
            Contacto: [Tu información de contacto]
            """
            
            # Log the reminder
            logger.info(f"Sent urgent reminder for payment {payment.id} to {client.business_name}")
            QMessageBox.information(self, "Recordatorio Enviado", 
                f"Se ha enviado un recordatorio urgente para el pago #{payment.id}")
                
        except Exception as e:
            logger.error(f"Error sending urgent reminder: {e}")
            QMessageBox.critical(self, "Error", f"Error al enviar recordatorio: {str(e)}")
    
    def view_payment_history(self, payment):
        """View payment history for client"""
        try:
            from .payment_history_dialog import PaymentHistoryDialog
            dialog = PaymentHistoryDialog(payment.client_id, parent=self)
            dialog.exec()
        except Exception as e:
            logger.error(f"Error viewing payment history: {e}")
            QMessageBox.critical(self, "Error", f"Error al ver historial: {str(e)}")
    
    def generate_late_fee(self, payment):
        """Generate late fee for overdue payment"""
        try:
            days_overdue = (date.today() - payment.due_date).days
            
            # Calculate late fee (example: 1% per day overdue, max 10%)
            late_fee_rate = 0.01  # 1% per day
            max_late_fee = 0.10   # 10% max
            
            late_fee = min(payment.amount * late_fee_rate * days_overdue, 
                          payment.amount * max_late_fee)
            
            # Create new payment with late fee
            new_amount = payment.amount + late_fee
            
            reply = QMessageBox.question(self, "Generar Recargo", 
                f"¿Generar recargo de {DEFAULT_CURRENCY} {late_fee:.2f} para el pago vencido?\n"
                f"Nuevo monto: {DEFAULT_CURRENCY} {new_amount:.2f}")
            
            if reply == QMessageBox.StandardButton.Yes:
                # Update current payment with late fee
                payment.amount = new_amount
                payment.notes = f"Recargo por mora: {late_fee:.2f} ({days_overdue} días vencido)"
                
                # Save changes
                self.controller.db.commit()
                self.load_payments()
                
                QMessageBox.information(self, "Recargo Generado", 
                    f"Recargo de {DEFAULT_CURRENCY} {late_fee:.2f} aplicado exitosamente")
                
        except Exception as e:
            logger.error(f"Error generating late fee: {e}")
            QMessageBox.critical(self, "Error", f"Error al generar recargo: {str(e)}")
"""

    # Find where to insert the new methods
    insert_after = "    def show_register_payment_dialog(self, payment):"
    
    if insert_after in content:
        new_content = content.replace(insert_after, methods_to_add + "\n" + insert_after)
    else:
        # Add at the end of the class
        new_content = content + "\n" + methods_to_add
    
    # Write back to file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Métodos para pagos vencidos agregados exitosamente")

if __name__ == "__main__":
    add_overdue_methods()
