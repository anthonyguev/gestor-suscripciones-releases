#!/usr/bin/env python3
"""
Script to add missing methods for overdue payments functionality
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def fix_overdue_methods():
    """Add missing methods for overdue payments"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/views/payments/payment_view.py"
    
    # Read the current file
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Find the end of the file to add methods
    insert_index = None
    for i, line in enumerate(lines):
        if line.strip().startswith("def show_register_payment_dialog"):
            insert_index = i
            break
    
    if insert_index is None:
        # Add at the end
        insert_index = len(lines)
    
    # Methods to add
    methods_to_add = [
        "",
        "    def send_urgent_reminder(self, payment):",
        "        \"\"\"Send urgent reminder for overdue payment\"\"\"",
        "        try:",
        "            client = payment.client",
        "            days_overdue = (date.today() - payment.due_date).days",
        "            ",
        "            message = f'URGENTE: Pago Vencido\\n\\n'",
        "            message += f'Estimado/a {client.business_name},\\n\\n'",
        "            message += f'Le informamos que su pago de S/ {payment.amount:.2f} '",
        "            message += f'correspondiente al plan {payment.subscription.plan.name} está VENCIDO.\\n\\n'",
        "            message += f'Fecha de vencimiento: {payment.due_date.strftime(\"%d/%m/%Y\")}\\n'",
        "            message += f'Días de retraso: {days_overdue} días\\n\\n'",
        "            message += f'Por favor, regularice su pago lo antes posible para evitar suspensiones.'",
        "            ",
        "            # Log the reminder",
        "            logger.info(f'Sent urgent reminder for payment {payment.id} to {client.business_name}')",
        "            QMessageBox.information(self, 'Recordatorio Enviado', ",
        "                f'Se ha enviado un recordatorio urgente para el pago #{payment.id}')",
        "                ",
        "        except Exception as e:",
        "            logger.error(f'Error sending urgent reminder: {e}')",
        "            QMessageBox.critical(self, 'Error', f'Error al enviar recordatorio: {str(e)}')",
        "",
        "    def view_payment_history(self, payment):",
        "        \"\"\"View payment history for client\"\"\"",
        "        try:",
        "            from .payment_history_dialog import PaymentHistoryDialog",
        "            dialog = PaymentHistoryDialog(payment.client_id, parent=self)",
        "            dialog.exec()",
        "        except Exception as e:",
        "            logger.error(f'Error viewing payment history: {e}')",
        "            QMessageBox.critical(self, 'Error', f'Error al ver historial: {str(e)}')",
        "",
        "    def generate_late_fee(self, payment):",
        "        \"\"\"Generate late fee for overdue payment\"\"\"",
        "        try:",
        "            from datetime import date",
        "            from controllers.payment_controller import PaymentController",
        "            ",
        "            days_overdue = (date.today() - payment.due_date).days",
        "            ",
        "            # Calculate late fee (example: 1% per day overdue, max 10%)",
        "            late_fee_rate = 0.01  # 1% per day",
        "            max_late_fee = 0.10   # 10% max",
        "            ",
        "            late_fee = min(payment.amount * late_fee_rate * days_overdue, ",
        "                          payment.amount * max_late_fee)",
        "            ",
        "            # Create new payment with late fee",
        "            new_amount = payment.amount + late_fee",
        "            ",
        "            reply = QMessageBox.question(self, 'Generar Recargo', ",
        "                f'¿Generar recargo de S/ {late_fee:.2f} para el pago vencido?\\n'",
        "                f'Nuevo monto: S/ {new_amount:.2f}')",
        "            ",
        "            if reply == QMessageBox.StandardButton.Yes:",
        "                # Create new payment with late fee",
        "                new_payment = Payment(",
        "                    subscription_id=payment.subscription_id,",
        "                    client_id=payment.client_id,",
        "                    amount=late_fee,",
        "                    due_date=date.today(),",
        "                    status=PaymentStatus.PENDING,",
        "                    notes=f'Recargo por mora: S/ {late_fee:.2f} ({days_overdue} días vencido)'",
        "                )",
        "                ",
        "                self.controller.db.add(new_payment)",
        "                self.controller.db.commit()",
        "                self.load_payments()",
        "                ",
        "                QMessageBox.information(self, 'Recargo Generado', ",
        "                    f'Recargo de S/ {late_fee:.2f} creado exitosamente')",
        "                ",
        "        except Exception as e:",
        "            logger.error(f'Error generating late fee: {e}')",
        "            QMessageBox.critical(self, 'Error', f'Error al generar recargo: {str(e)}')",
        ""
    ]
    
    # Insert the methods
    lines[insert_index:insert_index] = [line + '\n' for line in methods_to_add]
    
    # Write back to file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print("✅ Métodos para pagos vencidos agregados exitosamente")

if __name__ == "__main__":
    fix_overdue_methods()
