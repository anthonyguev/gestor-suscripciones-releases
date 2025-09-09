"""
Overdue Clients Report View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt, pyqtSignal
from controllers.payment_controller import PaymentController
from controllers.client_controller import ClientController
from config.settings import DEFAULT_CURRENCY
from datetime import date
import logging

logger = logging.getLogger(__name__)

class OverdueClientsReportView(QWidget):
    """Overdue clients report view"""
    
    refresh_signal = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.payment_controller = PaymentController()
        self.client_controller = ClientController()
        self.setup_ui()
        self.load_report()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        # Title
        title = QLabel("⚠️ Clientes en Mora")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Refresh button
        refresh_button = QPushButton("🔄 Actualizar")
        refresh_button.clicked.connect(self.load_report)
        header_layout.addWidget(refresh_button)
        
        # Export button
        export_button = QPushButton("📥 Exportar")
        export_button.clicked.connect(self.export_report)
        header_layout.addWidget(export_button)
        
        layout.addLayout(header_layout)
        
        # Summary
        self.summary_label = QLabel()
        self.summary_label.setStyleSheet("font-size: 14px; padding: 10px; background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 5px;")
        layout.addWidget(self.summary_label)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Cliente", "Documento", "Teléfono", "Email",
            "Días Vencido", "Monto Vencido", "Total Deuda", "Último Contacto"
        ])
        
        # Configure table
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        
        # Context menu
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def load_report(self):
        """Load overdue clients report"""
        try:
            # Get all overdue payments
            overdue_payments = self.payment_controller.get_overdue_payments()
            
            # Group by client
            client_debts = {}
            for payment in overdue_payments:
                client_id = payment.client_id
                if client_id not in client_debts:
                    client_debts[client_id] = {
                        'client': payment.client,
                        'payments': [],
                        'total_debt': 0,
                        'oldest_debt_days': 0
                    }
                
                client_debts[client_id]['payments'].append(payment)
                client_debts[client_id]['total_debt'] += payment.amount
                
                # Calculate days overdue
                days_overdue = (date.today() - payment.due_date).days
                if days_overdue > client_debts[client_id]['oldest_debt_days']:
                    client_debts[client_id]['oldest_debt_days'] = days_overdue
            
            # Update summary
            total_clients = len(client_debts)
            total_debt = sum(cd['total_debt'] for cd in client_debts.values())
            self.summary_label.setText(
                f"📊 Total: {total_clients} clientes en mora | "
                f"💰 Deuda total: {DEFAULT_CURRENCY} {total_debt:,.2f}"
            )
            
            # Populate table
            self.table.setRowCount(len(client_debts))
            
            for row, (client_id, debt_info) in enumerate(client_debts.items()):
                client = debt_info['client']
                
                # Client name
                self.table.setItem(row, 0, QTableWidgetItem(client.display_name))
                
                # Document
                self.table.setItem(row, 1, QTableWidgetItem(f"{client.document_type.value}: {client.document_number}"))
                
                # Phone
                self.table.setItem(row, 2, QTableWidgetItem(client.phone or "-"))
                
                # Email
                self.table.setItem(row, 3, QTableWidgetItem(client.email or "-"))
                
                # Days overdue
                days_item = QTableWidgetItem(str(debt_info['oldest_debt_days']))
                if debt_info['oldest_debt_days'] > 30:
                    days_item.setForeground(Qt.GlobalColor.red)
                elif debt_info['oldest_debt_days'] > 15:
                    days_item.setForeground(Qt.GlobalColor.darkYellow)
                self.table.setItem(row, 4, days_item)
                
                # Overdue amount
                overdue_amount = sum(p.amount for p in debt_info['payments'])
                amount_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {overdue_amount:.2f}")
                amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                amount_item.setForeground(Qt.GlobalColor.red)
                self.table.setItem(row, 5, amount_item)
                
                # Total debt
                total_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {debt_info['total_debt']:.2f}")
                total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                self.table.setItem(row, 6, total_item)
                
                # Last contact (placeholder)
                self.table.setItem(row, 7, QTableWidgetItem("-"))
            
        except Exception as e:
            logger.error(f"Error loading overdue clients report: {e}")
            QMessageBox.critical(self, "Error", f"Error al cargar reporte: {str(e)}")
    
    def show_context_menu(self, position):
        """Show context menu"""
        if self.table.currentRow() < 0:
            return
        
        from PyQt6.QtWidgets import QMenu
        from PyQt6.QtGui import QAction
        
        menu = QMenu()
        
        contact_action = QAction("📞 Contactar Cliente", self)
        contact_action.triggered.connect(self.contact_client)
        menu.addAction(contact_action)
        
        view_payments_action = QAction("💳 Ver Pagos Pendientes", self)
        view_payments_action.triggered.connect(self.view_payments)
        menu.addAction(view_payments_action)
        
        menu.exec(self.table.mapToGlobal(position))
    
    def contact_client(self):
        """Contact selected client"""
        row = self.table.currentRow()
        if row < 0:
            return
        
        client_name = self.table.item(row, 0).text()
        phone = self.table.item(row, 2).text()
        email = self.table.item(row, 3).text()
        
        info = f"Cliente: {client_name}\n"
        if phone != "-":
            info += f"Teléfono: {phone}\n"
        if email != "-":
            info += f"Email: {email}"
        
        QMessageBox.information(self, "Contactar Cliente", info)
    
    def view_payments(self):
        """View pending payments for selected client"""
        row = self.table.currentRow()
        if row < 0:
            return
        
        client_name = self.table.item(row, 0).text()
        QMessageBox.information(self, "Pagos Pendientes",
            f"Vista de pagos pendientes para {client_name} - En desarrollo")
    
    def export_report(self):
        """Export report to file"""
        QMessageBox.information(self, "Exportar", "Función de exportación en desarrollo")
    
    def refresh(self):
        """Refresh the report"""
        self.load_report()
