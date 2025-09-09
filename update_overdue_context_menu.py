#!/usr/bin/env python3
"""
Script to add complete context menu for overdue payments
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def update_overdue_context_menu():
    """Update the show_context_menu method to handle overdue payments"""
    
    # Read the current file
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/views/payments/payment_view.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find and replace the show_context_menu method
    old_method = """        if payment_type == "pending":
            # Register payment action
            register_action = QAction("💰 Registrar Pago", self)
            register_action.triggered.connect(lambda: self.show_register_payment_dialog(payment))
            menu.addAction(register_action)
            
            # Edit action
            edit_action = QAction("✏️ Editar", self)
            edit_action.triggered.connect(lambda: self.edit_payment(payment))
            menu.addAction(edit_action)
            
            menu.addSeparator()
            
            # Send reminder
            reminder_action = QAction("📧 Enviar Recordatorio", self)
            reminder_action.triggered.connect(lambda: self.send_reminder(payment))
            menu.addAction(reminder_action)
            
        else:  # paid
            # Generate invoice/receipt
            if not payment.invoiced:
                invoice_action = QAction("📄 Facturar", self)
                invoice_action.triggered.connect(lambda: self.generate_invoice(payment))
                menu.addAction(invoice_action)
                
                receipt_action = QAction("🧾 Boletear", self)
                receipt_action.triggered.connect(lambda: self.generate_receipt(payment))
                menu.addAction(receipt_action)
            
            # Attach document
            attach_action = QAction("📎 Adjuntar Documento", self)
            attach_action.triggered.connect(lambda: self.attach_document(payment))
            menu.addAction(attach_action)
            
            # View voucher
            if payment.voucher_path:
                view_voucher_action = QAction("👁️ Ver Comprobante", self)
                view_voucher_action.triggered.connect(lambda: self.view_voucher(payment))
                menu.addAction(view_voucher_action)"""

    new_method = """        if payment_type == "pending":
            # Register payment action
            register_action = QAction("💰 Registrar Pago", self)
            register_action.triggered.connect(lambda: self.show_register_payment_dialog(payment))
            menu.addAction(register_action)
            
            # Edit action
            edit_action = QAction("✏️ Editar", self)
            edit_action.triggered.connect(lambda: self.edit_payment(payment))
            menu.addAction(edit_action)
            
            menu.addSeparator()
            
            # Send reminder
            reminder_action = QAction("📧 Enviar Recordatorio", self)
            reminder_action.triggered.connect(lambda: self.send_reminder(payment))
            menu.addAction(reminder_action)
            
        elif payment_type == "overdue":
            # Register payment action (same as pending)
            register_action = QAction("💰 Registrar Pago", self)
            register_action.triggered.connect(lambda: self.show_register_payment_dialog(payment))
            menu.addAction(register_action)
            
            # Edit action
            edit_action = QAction("✏️ Editar", self)
            edit_action.triggered.connect(lambda: self.edit_payment(payment))
            menu.addAction(edit_action)
            
            # Send urgent reminder
            urgent_reminder_action = QAction("⚠️ Enviar Recordatorio Urgente", self)
            urgent_reminder_action.triggered.connect(lambda: self.send_urgent_reminder(payment))
            menu.addAction(urgent_reminder_action)
            
            # View payment history
            history_action = QAction("📊 Ver Historial", self)
            history_action.triggered.connect(lambda: self.view_payment_history(payment))
            menu.addAction(history_action)
            
            # Generate late fee
            late_fee_action = QAction("💸 Generar Recargo", self)
            late_fee_action.triggered.connect(lambda: self.generate_late_fee(payment))
            menu.addAction(late_fee_action)
            
        else:  # paid
            # Generate invoice/receipt
            if not payment.invoiced:
                invoice_action = QAction("📄 Facturar", self)
                invoice_action.triggered.connect(lambda: self.generate_invoice(payment))
                menu.addAction(invoice_action)
                
                receipt_action = QAction("🧾 Boletear", self)
                receipt_action.triggered.connect(lambda: self.generate_receipt(payment))
                menu.addAction(receipt_action)
            
            # Attach document
            attach_action = QAction("📎 Adjuntar Documento", self)
            attach_action.triggered.connect(lambda: self.attach_document(payment))
            menu.addAction(attach_action)
            
            # View voucher
            if payment.voucher_path:
                view_voucher_action = QAction("👁️ Ver Comprobante", self)
                view_voucher_action.triggered.connect(lambda: self.view_voucher(payment))
                menu.addAction(view_voucher_action)"""

    # Replace the method
    new_content = content.replace(old_method, new_method)
    
    # Write back to file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Menú contextual para pagos vencidos actualizado")
    print("✅ Se agregaron funcionalidades específicas para vencidos:")
    print("   - Registrar pago")
    print("   - Editar pago")
    print("   - Enviar recordatorio urgente")
    print("   - Ver historial de pagos")
    print("   - Generar recargo por mora")

if __name__ == "__main__":
    update_overdue_context_menu()
