"""
Payment History Dialog with detailed information
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QGroupBox, QTextEdit, QMessageBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from models.base import SessionLocal
from models.payment import Payment, PaymentStatus
from models.client import Client
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class PaymentHistoryDialog(QDialog):
    """Dialog to show detailed payment history for a client"""
    
    def __init__(self, client_id, parent=None):
        super().__init__(parent)
        self.client_id = client_id
        self.db = SessionLocal()
        self.client = self.db.query(Client).filter(Client.id == client_id).first()
        self.setup_ui()
        self.load_payment_history()
    
    def setup_ui(self):
        """Setup the UI"""
        self.setWindowTitle(f"Historial de Pagos - {self.client.business_name}")
        self.setModal(True)
        self.resize(1200, 700)
        
        layout = QVBoxLayout()
        
        # Header with client info
        header_group = QGroupBox("Información del Cliente")
        header_layout = QHBoxLayout()
        
        # Client details
        info_layout = QVBoxLayout()
        info_layout.addWidget(QLabel(f"<b>Cliente:</b> {self.client.business_name}"))
        info_layout.addWidget(QLabel(f"<b>RUC/DNI:</b> {self.client.document_number}"))
        info_layout.addWidget(QLabel(f"<b>Email:</b> {self.client.email or 'No registrado'}"))
        info_layout.addWidget(QLabel(f"<b>Teléfono:</b> {self.client.phone or 'No registrado'}"))
        header_layout.addLayout(info_layout)
        
        # Summary statistics
        stats_layout = QVBoxLayout()
        self.total_paid_label = QLabel("<b>Total Pagado:</b> S/ 0.00")
        self.pending_label = QLabel("<b>Pendiente:</b> S/ 0.00")
        self.overdue_label = QLabel("<b>Vencido:</b> S/ 0.00")
        stats_layout.addWidget(self.total_paid_label)
        stats_layout.addWidget(self.pending_label)
        stats_layout.addWidget(self.overdue_label)
        header_layout.addStretch()
        header_layout.addLayout(stats_layout)
        
        header_group.setLayout(header_layout)
        layout.addWidget(header_group)
        
        # Payment history table
        self.table = QTableWidget()
        self.table.setColumnCount(12)
        self.table.setHorizontalHeaderLabels([
            "ID", "Suscripción", "Plan", "Fecha Venc.", "Monto", 
            "Estado", "Fecha Pago", "Método", "Referencia", 
            "Banco", "Facturado", "Notas"
        ])
        
        # Configure table
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.setColumnHidden(0, True)  # Hide ID
        
        # Set column widths
        self.table.setColumnWidth(1, 100)  # Suscripción
        self.table.setColumnWidth(2, 150)  # Plan
        self.table.setColumnWidth(3, 100)  # Fecha Venc
        self.table.setColumnWidth(4, 100)  # Monto
        self.table.setColumnWidth(5, 100)  # Estado
        self.table.setColumnWidth(6, 100)  # Fecha Pago
        self.table.setColumnWidth(7, 120)  # Método
        self.table.setColumnWidth(8, 120)  # Referencia
        self.table.setColumnWidth(9, 120)  # Banco
        self.table.setColumnWidth(10, 80)  # Facturado
        
        # Enable double-click to view details
        self.table.itemDoubleClicked.connect(self.show_payment_details)
        
        layout.addWidget(self.table)
        
        # Details section
        self.details_group = QGroupBox("Detalles del Pago Seleccionado")
        details_layout = QVBoxLayout()
        
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setMaximumHeight(150)
        details_layout.addWidget(self.details_text)
        
        self.details_group.setLayout(details_layout)
        layout.addWidget(self.details_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        export_button = QPushButton("📊 Exportar")
        export_button.clicked.connect(self.export_history)
        button_layout.addWidget(export_button)
        
        button_layout.addStretch()
        
        close_button = QPushButton("Cerrar")
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_payment_history(self):
        """Load payment history for the client"""
        try:
            # Get all payments for this client
            payments = self.db.query(Payment).filter(
                Payment.client_id == self.client_id
            ).order_by(Payment.due_date.desc()).all()
            
            # Calculate statistics
            total_paid = 0
            total_pending = 0
            total_overdue = 0
            
            self.table.setRowCount(len(payments))
            
            for row, payment in enumerate(payments):
                # ID
                self.table.setItem(row, 0, QTableWidgetItem(str(payment.id)))
                
                # Subscription info
                if payment.subscription:
                    sub_item = QTableWidgetItem(f"#{payment.subscription.id}")
                    self.table.setItem(row, 1, sub_item)
                    
                    plan_item = QTableWidgetItem(payment.subscription.plan.name)
                    self.table.setItem(row, 2, plan_item)
                else:
                    self.table.setItem(row, 1, QTableWidgetItem("-"))
                    self.table.setItem(row, 2, QTableWidgetItem("-"))
                
                # Due date
                due_date_item = QTableWidgetItem(payment.due_date.strftime("%d/%m/%Y"))
                self.table.setItem(row, 3, due_date_item)
                
                # Amount
                amount_item = QTableWidgetItem(f"S/ {payment.amount:.2f}")
                amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                self.table.setItem(row, 4, amount_item)
                
                # Status
                status_item = QTableWidgetItem(payment.status.value.upper())
                if payment.status == PaymentStatus.PAID:
                    status_item.setForeground(Qt.GlobalColor.green)
                    total_paid += payment.amount
                elif payment.status == PaymentStatus.PENDING:
                    status_item.setForeground(Qt.GlobalColor.yellow)
                    total_pending += payment.amount
                elif payment.status == PaymentStatus.OVERDUE:
                    status_item.setForeground(Qt.GlobalColor.red)
                    total_overdue += payment.amount
                    total_pending += payment.amount  # Overdue is also pending
                self.table.setItem(row, 5, status_item)
                
                # Payment date
                if payment.payment_date:
                    payment_date_item = QTableWidgetItem(payment.payment_date.strftime("%d/%m/%Y"))
                else:
                    payment_date_item = QTableWidgetItem("-")
                self.table.setItem(row, 6, payment_date_item)
                
                # Payment method
                if payment.payment_method:
                    method_item = QTableWidgetItem(payment.payment_method.name)
                else:
                    method_item = QTableWidgetItem("-")
                self.table.setItem(row, 7, method_item)
                
                # Reference
                ref_item = QTableWidgetItem(payment.reference or "-")
                self.table.setItem(row, 8, ref_item)
                
                # Bank account
                if payment.bank_account:
                    bank_item = QTableWidgetItem(payment.bank_account.name)
                else:
                    bank_item = QTableWidgetItem("-")
                self.table.setItem(row, 9, bank_item)
                
                # Invoiced
                if payment.invoiced:
                    inv_item = QTableWidgetItem("✓")
                    inv_item.setForeground(Qt.GlobalColor.green)
                else:
                    inv_item = QTableWidgetItem("-")
                self.table.setItem(row, 10, inv_item)
                
                # Notes
                notes_item = QTableWidgetItem(payment.notes or "-")
                self.table.setItem(row, 11, notes_item)
            
            # Update statistics
            self.total_paid_label.setText(f"<b>Total Pagado:</b> S/ {total_paid:.2f}")
            self.pending_label.setText(f"<b>Pendiente:</b> S/ {total_pending:.2f}")
            self.overdue_label.setText(f"<b>Vencido:</b> S/ {total_overdue:.2f}")
            
        except Exception as e:
            logger.error(f"Error loading payment history: {e}")
            QMessageBox.critical(self, "Error", f"Error al cargar historial: {str(e)}")
    
    def show_payment_details(self, item):
        """Show detailed information for selected payment"""
        row = item.row()
        payment_id = int(self.table.item(row, 0).text())
        
        payment = self.db.query(Payment).filter(Payment.id == payment_id).first()
        if payment:
            details = f"""
<b>Información del Pago #{payment.id}</b>
<b>Cliente:</b> {payment.client.business_name}
<b>Suscripción:</b> {payment.subscription.plan.name if payment.subscription else 'N/A'}
<b>Período:</b> {payment.subscription.start_date.strftime('%d/%m/%Y')} - {payment.subscription.end_date.strftime('%d/%m/%Y') if payment.subscription else 'N/A'}

<b>Detalles Financieros:</b>
- Monto: S/ {payment.amount:.2f}
- Fecha Vencimiento: {payment.due_date.strftime('%d/%m/%Y')}
- Estado: {payment.status.value.upper()}
- Días Vencido: {payment.days_overdue if payment.is_overdue else 0}

<b>Información del Pago:</b>
- Fecha de Pago: {payment.payment_date.strftime('%d/%m/%Y') if payment.payment_date else 'No pagado'}
- Método: {payment.payment_method.name if payment.payment_method else 'N/A'}
- Referencia: {payment.reference or 'N/A'}
- Banco: {payment.bank_account.name if payment.bank_account else 'N/A'}

<b>Documentación:</b>
- Facturado: {'Sí' if payment.invoiced else 'No'}
- Número Documento: {payment.document_number or 'N/A'}
- Comprobante: {'Sí' if payment.voucher_path else 'No'}

<b>Notas:</b> {payment.notes or 'Sin notas'}
<b>Creado:</b> {payment.created_at.strftime('%d/%m/%Y %H:%M')}
<b>Actualizado:</b> {payment.updated_at.strftime('%d/%m/%Y %H:%M')}
            """
            self.details_text.setHtml(details.strip())
    
    def export_history(self):
        """Export payment history"""
        QMessageBox.information(self, "Exportar", "Función de exportación en desarrollo")
    
    def __del__(self):
        """Close database session"""
        if hasattr(self, 'db'):
            self.db.close()
