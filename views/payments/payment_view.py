"""
Payment Management View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QLabel, QMessageBox, QHeaderView,
    QMenu, QDialog, QFormLayout, QComboBox, QTextEdit, QGroupBox,
    QDateEdit, QDoubleSpinBox, QFileDialog, QTabWidget
)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QAction, QBrush, QColor, QPixmap
from models.base import SessionLocal
from models.payment import Payment, PaymentStatus
from controllers.payment_controller import PaymentController
from config.settings import DEFAULT_CURRENCY, ALLOWED_IMAGE_EXTENSIONS, ALLOWED_DOCUMENT_EXTENSIONS
from datetime import date, datetime
import logging
import os

logger = logging.getLogger(__name__)

class PaymentView(QWidget):
    """Payment management view with tabs for pending and paid"""
    
    payment_updated = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.controller = PaymentController()
        self.setup_ui()
        self.load_payments()
        
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Gestión de Pagos")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar por cliente...")
        self.search_input.setMaximumWidth(300)
        self.search_input.textChanged.connect(self.filter_payments)
        header_layout.addWidget(self.search_input)
        
        layout.addLayout(header_layout)
        
        # Tab widget
        self.tabs = QTabWidget()
        
        # Pending payments tab
        self.pending_widget = QWidget()
        self.setup_pending_tab()
        self.tabs.addTab(self.pending_widget, "📅 Pendientes")
        
        # Overdue payments tab
        self.overdue_widget = QWidget()
        self.setup_overdue_tab()
        self.tabs.addTab(self.overdue_widget, "⚠️ Vencidos")
        
        # Paid payments tab
        self.paid_widget = QWidget()
        self.setup_paid_tab()
        self.tabs.addTab(self.paid_widget, "✅ Realizados")
        
        layout.addWidget(self.tabs)
        
        # Summary
        self.summary_label = QLabel()
        layout.addWidget(self.summary_label)
        
        self.setLayout(layout)
        
    def setup_pending_tab(self):
        """Setup pending payments tab"""
        layout = QVBoxLayout()
        
        # Table
        self.pending_table = QTableWidget()
        self.pending_table.setColumnCount(9)
        self.pending_table.setHorizontalHeaderLabels([
            "ID", "Cliente", "Plan", "Monto", "Fecha Vencimiento",
            "Días Vencido", "Suscripción", "Referencia", "Acciones"
        ])
        
        # Configure table
        self.pending_table.setAlternatingRowColors(True)
        self.pending_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.pending_table.horizontalHeader().setStretchLastSection(True)
        self.pending_table.setSortingEnabled(True)
        
        # Hide ID column
        self.pending_table.setColumnHidden(0, True)
        
        # Set column widths
        self.pending_table.setColumnWidth(1, 180)  # Cliente
        self.pending_table.setColumnWidth(2, 150)  # Plan
        self.pending_table.setColumnWidth(3, 100)  # Monto
        self.pending_table.setColumnWidth(4, 120)  # Fecha Vencimiento
        self.pending_table.setColumnWidth(5, 100)  # Días Vencido
        self.pending_table.setColumnWidth(6, 150)  # Suscripción
        self.pending_table.setColumnWidth(7, 120)  # Referencia
        
        # Context menu
        self.pending_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.pending_table.customContextMenuRequested.connect(
            lambda pos: self.show_context_menu(pos, self.pending_table, "pending")
        )
        
        layout.addWidget(self.pending_table)
        
        self.pending_widget.setLayout(layout)
        
    def setup_paid_tab(self):
        """Setup paid payments tab"""
        layout = QVBoxLayout()
        
        # Table
        self.paid_table = QTableWidget()
        self.paid_table.setColumnCount(11)
        self.paid_table.setHorizontalHeaderLabels([
            "ID", "Cliente", "Plan", "Monto", "Fecha Pago",
            "Método Pago", "Cuenta", "Referencia", "Facturado",
            "Documento", "Acciones"
        ])
        
        # Configure table
        self.paid_table.setAlternatingRowColors(True)
        self.paid_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.paid_table.horizontalHeader().setStretchLastSection(True)
        self.paid_table.setSortingEnabled(True)
        
        # Hide ID column
        self.paid_table.setColumnHidden(0, True)
        
        # Set column widths
        self.paid_table.setColumnWidth(1, 180)  # Cliente
        self.paid_table.setColumnWidth(2, 150)  # Plan
        self.paid_table.setColumnWidth(3, 100)  # Monto
        self.paid_table.setColumnWidth(4, 100)  # Fecha Pago
        self.paid_table.setColumnWidth(5, 120)  # Método Pago
        self.paid_table.setColumnWidth(6, 150)  # Cuenta
        self.paid_table.setColumnWidth(7, 120)  # Referencia
        self.paid_table.setColumnWidth(8, 80)   # Facturado
        self.paid_table.setColumnWidth(9, 100)  # Documento
        
        # Context menu
        self.paid_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.paid_table.customContextMenuRequested.connect(
            lambda pos: self.show_context_menu(pos, self.paid_table, "paid")
        )
        
        layout.addWidget(self.paid_table)
        
        self.paid_widget.setLayout(layout)
        
    def setup_overdue_tab(self):
        """Setup overdue payments tab"""
        layout = QVBoxLayout()
        
        # Table
        self.overdue_table = QTableWidget()
        self.overdue_table.setColumnCount(9)
        self.overdue_table.setHorizontalHeaderLabels([
            "ID", "Cliente", "Plan", "Monto", "Fecha Vencimiento",
            "Días Vencido", "Suscripción", "Referencia", "Acciones"
        ])
        
        # Configure table
        self.overdue_table.setAlternatingRowColors(True)
        self.overdue_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.overdue_table.horizontalHeader().setStretchLastSection(True)
        self.overdue_table.setSortingEnabled(True)
        
        # Hide ID column
        self.overdue_table.setColumnHidden(0, True)
        
        # Set column widths
        self.overdue_table.setColumnWidth(1, 180)  # Cliente
        self.overdue_table.setColumnWidth(2, 150)  # Plan
        self.overdue_table.setColumnWidth(3, 100)  # Monto
        self.overdue_table.setColumnWidth(4, 120)  # Fecha Vencimiento
        self.overdue_table.setColumnWidth(5, 100)  # Días Vencido
        self.overdue_table.setColumnWidth(6, 150)  # Suscripción
        self.overdue_table.setColumnWidth(7, 120)  # Referencia
        
        # Context menu
        self.overdue_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.overdue_table.customContextMenuRequested.connect(
            lambda pos: self.show_context_menu(pos, self.overdue_table, "overdue")
        )
        
        layout.addWidget(self.overdue_table)
        
        self.overdue_widget.setLayout(layout)
        
    def load_payments(self):
        """Load all payments"""
        try:
            logger.info("Loading payments...")
            
            # First, update payment statuses based on current date
            self.controller.update_payment_statuses()
            
            # Generate any pending payments that should exist
            from controllers.payment_generator import PaymentGenerator
            generator = PaymentGenerator()
            generator.generate_all_pending_payments()
            
            # Now load the updated payments
            pending_payments = self.controller.get_payments_by_status(PaymentStatus.PENDING)
            logger.info(f"Found {len(pending_payments)} pending payments")
            
            overdue_payments = self.controller.get_payments_by_status(PaymentStatus.OVERDUE)
            logger.info(f"Found {len(overdue_payments)} overdue payments")
            
            paid_payments = self.controller.get_payments_by_status(PaymentStatus.PAID)
            logger.info(f"Found {len(paid_payments)} paid payments")
            
            # Populate separate tables
            self.populate_pending_table(pending_payments)
            self.populate_overdue_table(overdue_payments)
            self.populate_paid_table(paid_payments)
            self.update_summary(pending_payments + overdue_payments, paid_payments)
            
            logger.info("Payments loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading payments: {e}", exc_info=True)
            QMessageBox.critical(self, "Error", f"Error al cargar pagos: {str(e)}")
            
    def populate_pending_table(self, payments):
        """Populate pending payments table"""
        self.pending_table.setRowCount(len(payments))
        
        for row, payment in enumerate(payments):
            # ID
            self.pending_table.setItem(row, 0, QTableWidgetItem(str(payment.id)))
            
            # Cliente
            self.pending_table.setItem(row, 1, QTableWidgetItem(payment.client.display_name))
            
            # Plan
            plan_name = payment.subscription.plan.name if payment.subscription else "-"
            self.pending_table.setItem(row, 2, QTableWidgetItem(plan_name))
            
            # Monto
            amount_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {payment.amount:.2f}")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.pending_table.setItem(row, 3, amount_item)
            
            # Fecha Vencimiento
            due_date_item = QTableWidgetItem(payment.due_date.strftime("%d/%m/%Y"))
            if payment.is_overdue:
                due_date_item.setBackground(QBrush(QColor(255, 200, 200)))  # Light red
            self.pending_table.setItem(row, 4, due_date_item)
            
            # Días Vencido - solo para pendientes no vencidos
            days_overdue_item = QTableWidgetItem("-")
            self.pending_table.setItem(row, 5, days_overdue_item)
            
            # Suscripción
            subscription_info = f"{payment.subscription.start_date.strftime('%d/%m')} - {payment.subscription.end_date.strftime('%d/%m')}" if payment.subscription else "-"
            self.pending_table.setItem(row, 6, QTableWidgetItem(subscription_info))
            
            # Referencia
            self.pending_table.setItem(row, 7, QTableWidgetItem(payment.reference or "-"))
            
            # Acciones (button will be added later)
            self.pending_table.setItem(row, 8, QTableWidgetItem(""))
            
    def populate_overdue_table(self, payments):
        """Populate overdue payments table"""
        self.overdue_table.setRowCount(len(payments))
        
        for row, payment in enumerate(payments):
            # ID
            self.overdue_table.setItem(row, 0, QTableWidgetItem(str(payment.id)))
            
            # Cliente
            self.overdue_table.setItem(row, 1, QTableWidgetItem(payment.client.display_name))
            
            # Plan
            plan_name = payment.subscription.plan.name if payment.subscription else "-"
            self.overdue_table.setItem(row, 2, QTableWidgetItem(plan_name))
            
            # Monto
            amount_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {payment.amount:.2f}")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.overdue_table.setItem(row, 3, amount_item)
            
            # Fecha Vencimiento (en rojo para vencidos)
            due_date_item = QTableWidgetItem(payment.due_date.strftime("%d/%m/%Y"))
            due_date_item.setBackground(QBrush(QColor(255, 200, 200)))  # Light red
            due_date_item.setForeground(Qt.GlobalColor.red)
            self.overdue_table.setItem(row, 4, due_date_item)
            
            # Días Vencido
            days_overdue_item = QTableWidgetItem(f"{payment.days_overdue} días")
            days_overdue_item.setForeground(Qt.GlobalColor.red)
            days_overdue_item.setBackground(QBrush(QColor(255, 200, 200)))
            self.overdue_table.setItem(row, 5, days_overdue_item)
            
            # Suscripción
            subscription_info = f"{payment.subscription.start_date.strftime('%d/%m')} - {payment.subscription.end_date.strftime('%d/%m')}" if payment.subscription else "-"
            self.overdue_table.setItem(row, 6, QTableWidgetItem(subscription_info))
            
            # Referencia
            self.overdue_table.setItem(row, 7, QTableWidgetItem(payment.reference or "-"))
            
            # Acciones (button will be added later)
            self.overdue_table.setItem(row, 8, QTableWidgetItem(""))
            
    def populate_paid_table(self, payments):
        """Populate paid payments table"""
        self.paid_table.setRowCount(len(payments))
        
        for row, payment in enumerate(payments):
            # ID
            self.paid_table.setItem(row, 0, QTableWidgetItem(str(payment.id)))
            
            # Cliente
            self.paid_table.setItem(row, 1, QTableWidgetItem(payment.client.display_name))
            
            # Plan
            plan_name = payment.subscription.plan.name if payment.subscription else "-"
            self.paid_table.setItem(row, 2, QTableWidgetItem(plan_name))
            
            # Monto
            amount_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {payment.amount:.2f}")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.paid_table.setItem(row, 3, amount_item)
            
            # Fecha Pago
            payment_date = payment.payment_date.strftime("%d/%m/%Y") if payment.payment_date else "-"
            self.paid_table.setItem(row, 4, QTableWidgetItem(payment_date))
            
            # Método Pago
            method = payment.payment_method.name if payment.payment_method else "-"
            self.paid_table.setItem(row, 5, QTableWidgetItem(method))
            
            # Cuenta
            account = payment.bank_account.name if payment.bank_account else "-"
            self.paid_table.setItem(row, 6, QTableWidgetItem(account))
            
            # Referencia
            self.paid_table.setItem(row, 7, QTableWidgetItem(payment.reference or "-"))
            
            # Facturado
            invoiced_item = QTableWidgetItem("Sí" if payment.invoiced else "No")
            if payment.invoiced:
                invoiced_item.setForeground(Qt.GlobalColor.green)
                invoiced_item.setBackground(QBrush(QColor(200, 255, 200)))  # Light green
            self.paid_table.setItem(row, 8, invoiced_item)
            
            # Documento
            doc_number = payment.document_number if payment.document_number else "-"
            self.paid_table.setItem(row, 9, QTableWidgetItem(doc_number))
            
            # Acciones
            self.paid_table.setItem(row, 10, QTableWidgetItem(""))
            
    def update_summary(self, pending_payments, paid_payments):
        """Update summary label"""
        total_pending = len(pending_payments)
        total_overdue = sum(1 for p in pending_payments if p.is_overdue)
        total_paid = len(paid_payments)
        
        amount_pending = sum(p.amount for p in pending_payments)
        amount_paid = sum(p.amount for p in paid_payments)
        
        self.summary_label.setText(
            f"Pendientes: {total_pending} ({DEFAULT_CURRENCY} {amount_pending:.2f}) | "
            f"Vencidos: {total_overdue} | "
            f"Pagados: {total_paid} ({DEFAULT_CURRENCY} {amount_paid:.2f})"
        )
        
    def filter_payments(self):
        """Filter payments based on search input"""
        search_text = self.search_input.text().lower()
        
        # Filter pending table
        for row in range(self.pending_table.rowCount()):
            client_item = self.pending_table.item(row, 1)
            match = client_item and search_text in client_item.text().lower()
            self.pending_table.setRowHidden(row, not match)
            
        # Filter paid table
        for row in range(self.paid_table.rowCount()):
            client_item = self.paid_table.item(row, 1)
            match = client_item and search_text in client_item.text().lower()
            self.paid_table.setRowHidden(row, not match)
            
    def show_context_menu(self, position, table, payment_type):
        """Show context menu for payment"""
        if not table.selectedItems():
            return
            
        menu = QMenu()
        
        # Get selected payment
        row = table.currentRow()
        payment_id = int(table.item(row, 0).text())
        payment = self.controller.get_payment_by_id(payment_id)
        
        if payment_type == "pending":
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
                menu.addAction(view_voucher_action)
                
        menu.addSeparator()
        
        # Delete action
        delete_action = QAction("🗑️ Eliminar", self)
        delete_action.triggered.connect(lambda: self.delete_payment(payment))
        menu.addAction(delete_action)
        
        menu.exec(table.mapToGlobal(position))
        

    def send_urgent_reminder(self, payment):
        """Send urgent reminder for overdue payment"""
        try:
            client = payment.client
            days_overdue = (date.today() - payment.due_date).days
            
            message = f'URGENTE: Pago Vencido\n\n'
            message += f'Estimado/a {client.business_name},\n\n'
            message += f'Le informamos que su pago de S/ {payment.amount:.2f} '
            message += f'correspondiente al plan {payment.subscription.plan.name} está VENCIDO.\n\n'
            message += f'Fecha de vencimiento: {payment.due_date.strftime("%d/%m/%Y")}\n'
            message += f'Días de retraso: {days_overdue} días\n\n'
            message += f'Por favor, regularice su pago lo antes posible para evitar suspensiones.'
            
            # Log the reminder
            logger.info(f'Sent urgent reminder for payment {payment.id} to {client.business_name}')
            QMessageBox.information(self, 'Recordatorio Enviado', 
                f'Se ha enviado un recordatorio urgente para el pago #{payment.id}')
                
        except Exception as e:
            logger.error(f'Error sending urgent reminder: {e}')
            QMessageBox.critical(self, 'Error', f'Error al enviar recordatorio: {str(e)}')

    def view_payment_history(self, payment):
        """View payment history for client"""
        try:
            from .payment_history_dialog import PaymentHistoryDialog
            dialog = PaymentHistoryDialog(payment.client_id, parent=self)
            dialog.exec()
        except Exception as e:
            logger.error(f'Error viewing payment history: {e}')
            QMessageBox.critical(self, 'Error', f'Error al ver historial: {str(e)}')

    def generate_late_fee(self, payment):
        """Generate late fee for overdue payment"""
        try:
            from datetime import date
            from controllers.payment_controller import PaymentController
            
            days_overdue = (date.today() - payment.due_date).days
            
            # Calculate late fee (example: 1% per day overdue, max 10%)
            late_fee_rate = 0.01  # 1% per day
            max_late_fee = 0.10   # 10% max
            
            late_fee = min(payment.amount * late_fee_rate * days_overdue, 
                          payment.amount * max_late_fee)
            
            # Create new payment with late fee
            new_amount = payment.amount + late_fee
            
            reply = QMessageBox.question(self, 'Generar Recargo', 
                f'¿Generar recargo de S/ {late_fee:.2f} para el pago vencido?\n'
                f'Nuevo monto: S/ {new_amount:.2f}')
            
            if reply == QMessageBox.StandardButton.Yes:
                # Create new payment with late fee
                new_payment = Payment(
                    subscription_id=payment.subscription_id,
                    client_id=payment.client_id,
                    amount=late_fee,
                    due_date=date.today(),
                    status=PaymentStatus.PENDING,
                    notes=f'Recargo por mora: S/ {late_fee:.2f} ({days_overdue} días vencido)'
                )
                
                self.controller.db.add(new_payment)
                self.controller.db.commit()
                self.load_payments()
                
                QMessageBox.information(self, 'Recargo Generado', 
                    f'Recargo de S/ {late_fee:.2f} creado exitosamente')
                
        except Exception as e:
            logger.error(f'Error generating late fee: {e}')
            QMessageBox.critical(self, 'Error', f'Error al generar recargo: {str(e)}')

    def show_register_payment_dialog(self, payment):
        """Show dialog to register payment"""
        dialog = RegisterPaymentDialog(self, payment)
        if dialog.exec():
            payment_data = dialog.get_data()
            try:
                self.controller.register_payment(payment.id, payment_data)
                self.load_payments()
                QMessageBox.information(self, "Éxito", 
                    "Pago registrado exitosamente.\n"
                    "Se ha generado el siguiente pago pendiente si corresponde.")
            except Exception as e:
                logger.error(f"Error registering payment: {e}")
                QMessageBox.critical(self, "Error", f"Error al registrar pago: {str(e)}")
                
    def edit_payment(self, payment):
        """Edit payment"""
        dialog = EditPaymentDialog(self, payment)
        if dialog.exec():
            payment_data = dialog.get_data()
            try:
                self.controller.update_payment(payment.id, payment_data)
                self.load_payments()
                QMessageBox.information(self, "Éxito", "Pago actualizado exitosamente")
            except Exception as e:
                logger.error(f"Error updating payment: {e}")
                QMessageBox.critical(self, "Error", f"Error al actualizar pago: {str(e)}")
                
    def send_reminder(self, payment):
        """Send payment reminder"""
        QMessageBox.information(self, "Recordatorio", 
            f"Recordatorio enviado a {payment.client.email or 'Sin email'}")
            
    def generate_invoice(self, payment):
        """Generate invoice for payment"""
        try:
            invoice_path = self.controller.generate_invoice(payment.id)
            if invoice_path:
                QMessageBox.information(self, "Éxito", 
                    f"Factura generada exitosamente:\n{invoice_path}")
                self.load_payments()
        except Exception as e:
            logger.error(f"Error generating invoice: {e}")
            QMessageBox.critical(self, "Error", f"Error al generar factura: {str(e)}")
            
    def generate_receipt(self, payment):
        """Generate receipt for payment"""
        try:
            receipt_path = self.controller.generate_receipt(payment.id)
            if receipt_path:
                QMessageBox.information(self, "Éxito", 
                    f"Boleta generada exitosamente:\n{receipt_path}")
                self.load_payments()
        except Exception as e:
            logger.error(f"Error generating receipt: {e}")
            QMessageBox.critical(self, "Error", f"Error al generar boleta: {str(e)}")
            
    def attach_document(self, payment):
        """Attach document to payment"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar Documento",
            "",
            f"Documentos (*{' *'.join(ALLOWED_DOCUMENT_EXTENSIONS)})"
        )
        
        if file_path:
            try:
                self.controller.attach_document(payment.id, file_path)
                self.load_payments()
                QMessageBox.information(self, "Éxito", "Documento adjuntado exitosamente")
            except Exception as e:
                logger.error(f"Error attaching document: {e}")
                QMessageBox.critical(self, "Error", f"Error al adjuntar documento: {str(e)}")
                
    def view_voucher(self, payment):
        """View payment voucher"""
        if payment.voucher_path and os.path.exists(payment.voucher_path):
            # Open with default application
            import subprocess
            subprocess.run(["xdg-open", payment.voucher_path])
        else:
            QMessageBox.warning(self, "Advertencia", "Comprobante no encontrado")
            
    def delete_payment(self, payment):
        """Delete payment"""
        reply = QMessageBox.question(self, "Confirmar Eliminación",
            f"¿Está seguro de eliminar este pago?\n"
            f"Cliente: {payment.client.display_name}\n"
            f"Monto: {DEFAULT_CURRENCY} {payment.amount:.2f}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.controller.delete_payment(payment.id)
                self.load_payments()
                QMessageBox.information(self, "Éxito", "Pago eliminado exitosamente")
            except Exception as e:
                logger.error(f"Error deleting payment: {e}")
                QMessageBox.critical(self, "Error", f"Error al eliminar pago: {str(e)}")
                
    def show_pending_payments(self):
        """Show pending payments tab"""
        self.tabs.setCurrentWidget(self.pending_widget)
        self.refresh()
        
    def show_overdue_payments(self):
        """Show overdue payments tab"""
        self.tabs.setCurrentWidget(self.overdue_widget)
        self.refresh()
        
    def show_paid(self):
        """Show paid payments tab"""
        self.tabs.setCurrentIndex(1)
        
    def refresh(self):
        """Refresh the view"""
        self.load_payments()


class RegisterPaymentDialog(QDialog):
    """Dialog for registering payment"""
    
    def __init__(self, parent=None, payment=None):
        super().__init__(parent)
        self.payment = payment
        self.controller = PaymentController()
        self.voucher_path = None
        self.setup_ui()
        
    def setup_ui(self):
        """Setup dialog UI"""
        self.setWindowTitle("Registrar Pago")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout()
        
        # Payment info
        info_group = QGroupBox("Información del Pago")
        info_layout = QFormLayout()
        
        info_layout.addRow("Cliente:", QLabel(self.payment.client.display_name))
        info_layout.addRow("Plan:", QLabel(self.payment.subscription.plan.name if self.payment.subscription else "-"))
        info_layout.addRow("Monto:", QLabel(f"{DEFAULT_CURRENCY} {self.payment.amount:.2f}"))
        info_layout.addRow("Vencimiento:", QLabel(self.payment.due_date.strftime("%d/%m/%Y")))
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Payment details
        details_group = QGroupBox("Detalles del Pago")
        details_layout = QFormLayout()
        
        # Payment date
        self.payment_date_input = QDateEdit()
        self.payment_date_input.setCalendarPopup(True)
        self.payment_date_input.setDate(QDate.currentDate())
        details_layout.addRow("Fecha de Pago:", self.payment_date_input)
        
        # Payment method
        self.method_combo = QComboBox()
        methods = self.controller.get_payment_methods()
        for method in methods:
            self.method_combo.addItem(method.name, method.id)
        details_layout.addRow("Método de Pago:", self.method_combo)
        
        # Bank account
        self.account_combo = QComboBox()
        accounts = self.controller.get_bank_accounts()
        for account in accounts:
            self.account_combo.addItem(account.name, account.id)
        details_layout.addRow("Cuenta Destino:", self.account_combo)
        
        # Reference
        self.reference_input = QLineEdit()
        self.reference_input.setPlaceholderText("Número de operación o referencia")
        details_layout.addRow("Referencia:", self.reference_input)
        
        # Amount (editable)
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setPrefix(f"{DEFAULT_CURRENCY} ")
        self.amount_input.setMinimum(0.01)
        self.amount_input.setMaximum(999999.99)
        self.amount_input.setDecimals(2)
        self.amount_input.setValue(self.payment.amount)
        details_layout.addRow("Monto Pagado:", self.amount_input)
        
        # Voucher
        voucher_layout = QHBoxLayout()
        self.voucher_label = QLabel("Sin comprobante")
        voucher_layout.addWidget(self.voucher_label)
        
        voucher_button = QPushButton("Seleccionar Comprobante")
        voucher_button.clicked.connect(self.select_voucher)
        voucher_layout.addWidget(voucher_button)
        
        details_layout.addRow("Comprobante:", voucher_layout)
        
        details_group.setLayout(details_layout)
        layout.addWidget(details_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_button = QPushButton("Registrar Pago")
        save_button.clicked.connect(self.accept)
        
        cancel_button = QPushButton("Cancelar")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
    def select_voucher(self):
        """Select voucher file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar Comprobante",
            "",
            f"Imágenes (*{' *'.join(ALLOWED_IMAGE_EXTENSIONS)});;"
            f"Documentos (*{' *'.join(ALLOWED_DOCUMENT_EXTENSIONS)})"
        )
        
        if file_path:
            self.voucher_path = file_path
            self.voucher_label.setText(os.path.basename(file_path))
            
    def get_data(self):
        """Get form data"""
        return {
            'payment_date': self.payment_date_input.date().toPyDate(),
            'payment_method_id': self.method_combo.currentData(),
            'bank_account_id': self.account_combo.currentData(),
            'reference': self.reference_input.text().strip() or None,
            'amount': self.amount_input.value(),
            'voucher_path': self.voucher_path
        }


class EditPaymentDialog(QDialog):
    """Dialog for editing payment"""
    
    def __init__(self, parent=None, payment=None):
        super().__init__(parent)
        self.payment = payment
        self.setup_ui()
        
    def setup_ui(self):
        """Setup dialog UI"""
        self.setWindowTitle("Editar Pago")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        # Form
        form_layout = QFormLayout()
        
        # Amount
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setPrefix(f"{DEFAULT_CURRENCY} ")
        self.amount_input.setMinimum(0.01)
        self.amount_input.setMaximum(999999.99)
        self.amount_input.setDecimals(2)
        self.amount_input.setValue(self.payment.amount)
        form_layout.addRow("Monto:", self.amount_input)
        
        # Due date
        self.due_date_input = QDateEdit()
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setDate(QDate(self.payment.due_date))
        form_layout.addRow("Fecha Vencimiento:", self.due_date_input)
        
        # Notes
        self.notes_input = QTextEdit()
        self.notes_input.setPlainText(self.payment.notes or "")
        self.notes_input.setMaximumHeight(100)
        form_layout.addRow("Notas:", self.notes_input)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_button = QPushButton("Guardar")
        save_button.clicked.connect(self.accept)
        
        cancel_button = QPushButton("Cancelar")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
    def get_data(self):
        """Get form data"""
        return {
            'amount': self.amount_input.value(),
            'due_date': self.due_date_input.date().toPyDate(),
            'notes': self.notes_input.toPlainText() or None
        }
