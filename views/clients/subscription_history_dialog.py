"""
Subscription History Dialog with detailed information
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QGroupBox, QTextEdit, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from models.base import SessionLocal
from models.subscription import Subscription, SubscriptionStatus
from models.client import Client
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class SubscriptionHistoryDialog(QDialog):
    """Dialog to show detailed subscription history for a client"""
    
    def __init__(self, client_id, parent=None):
        super().__init__(parent)
        self.client_id = client_id
        self.db = SessionLocal()
        self.client = self.db.query(Client).filter(Client.id == client_id).first()
        self.setup_ui()
        self.load_subscription_history()
    
    def setup_ui(self):
        """Setup the UI"""
        self.setWindowTitle(f"Historial de Suscripciones - {self.client.business_name}")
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
        header_layout.addLayout(info_layout)
        
        # Summary statistics
        stats_layout = QVBoxLayout()
        self.active_subs_label = QLabel("<b>Suscripciones Activas:</b> 0")
        self.total_value_label = QLabel("<b>Valor Total Mensual:</b> S/ 0.00")
        self.total_subs_label = QLabel("<b>Total Histórico:</b> 0")
        stats_layout.addWidget(self.active_subs_label)
        stats_layout.addWidget(self.total_value_label)
        stats_layout.addWidget(self.total_subs_label)
        header_layout.addStretch()
        header_layout.addLayout(stats_layout)
        
        header_group.setLayout(header_layout)
        layout.addWidget(header_group)
        
        # Subscription history table
        self.table = QTableWidget()
        self.table.setColumnCount(13)
        self.table.setHorizontalHeaderLabels([
            "ID", "Plan", "Estado", "Inicio", "Fin", 
            "Precio Base", "Descuento", "Precio Final", 
            "Auto-Renovar", "Tipo Cobro", "Días Antes", 
            "Último Pago", "Notas"
        ])
        
        # Configure table
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.setColumnHidden(0, True)  # Hide ID
        
        # Set column widths
        self.table.setColumnWidth(1, 150)  # Plan
        self.table.setColumnWidth(2, 100)  # Estado
        self.table.setColumnWidth(3, 100)  # Inicio
        self.table.setColumnWidth(4, 100)  # Fin
        self.table.setColumnWidth(5, 100)  # Precio Base
        self.table.setColumnWidth(6, 80)   # Descuento
        self.table.setColumnWidth(7, 100)  # Precio Final
        self.table.setColumnWidth(8, 100)  # Auto-Renovar
        self.table.setColumnWidth(9, 120)  # Tipo Cobro
        self.table.setColumnWidth(10, 80)  # Días Antes
        self.table.setColumnWidth(11, 100) # Último Pago
        
        # Enable double-click to view details
        self.table.itemDoubleClicked.connect(self.show_subscription_details)
        
        layout.addWidget(self.table)
        
        # Details section
        self.details_group = QGroupBox("Detalles de la Suscripción Seleccionada")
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
    
    def load_subscription_history(self):
        """Load subscription history for the client"""
        try:
            # Get all subscriptions for this client
            subscriptions = self.db.query(Subscription).filter(
                Subscription.client_id == self.client_id
            ).order_by(Subscription.created_at.desc()).all()
            
            # Calculate statistics
            active_count = 0
            total_monthly_value = 0
            
            self.table.setRowCount(len(subscriptions))
            
            for row, sub in enumerate(subscriptions):
                # ID
                self.table.setItem(row, 0, QTableWidgetItem(str(sub.id)))
                
                # Plan
                plan_item = QTableWidgetItem(sub.plan.name)
                self.table.setItem(row, 1, plan_item)
                
                # Status
                status_item = QTableWidgetItem(sub.status.value.upper())
                if sub.status == SubscriptionStatus.ACTIVE:
                    status_item.setForeground(Qt.GlobalColor.green)
                    active_count += 1
                    total_monthly_value += sub.actual_price
                elif sub.status == SubscriptionStatus.EXPIRED:
                    status_item.setForeground(Qt.GlobalColor.red)
                elif sub.status == SubscriptionStatus.PAUSED:
                    status_item.setForeground(Qt.GlobalColor.yellow)
                elif sub.status == SubscriptionStatus.CANCELLED:
                    status_item.setForeground(Qt.GlobalColor.gray)
                self.table.setItem(row, 2, status_item)
                
                # Start date
                start_item = QTableWidgetItem(sub.start_date.strftime("%d/%m/%Y"))
                self.table.setItem(row, 3, start_item)
                
                # End date
                end_item = QTableWidgetItem(sub.end_date.strftime("%d/%m/%Y"))
                if sub.is_expired:
                    end_item.setForeground(Qt.GlobalColor.red)
                self.table.setItem(row, 4, end_item)
                
                # Base price
                base_price = sub.custom_price if sub.custom_price else sub.plan.total
                base_item = QTableWidgetItem(f"S/ {base_price:.2f}")
                base_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                self.table.setItem(row, 5, base_item)
                
                # Discount
                if sub.discount_percentage:
                    disc_item = QTableWidgetItem(f"{sub.discount_percentage:.0f}%")
                    disc_item.setForeground(Qt.GlobalColor.darkGreen)
                else:
                    disc_item = QTableWidgetItem("-")
                self.table.setItem(row, 6, disc_item)
                
                # Final price
                final_item = QTableWidgetItem(f"S/ {sub.actual_price:.2f}")
                final_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                final_item.setFont(QFont("", -1, QFont.Weight.Bold))
                self.table.setItem(row, 7, final_item)
                
                # Auto-renew
                auto_item = QTableWidgetItem("✓" if sub.auto_renew else "✗")
                auto_item.setForeground(Qt.GlobalColor.green if sub.auto_renew else Qt.GlobalColor.red)
                self.table.setItem(row, 8, auto_item)
                
                # Billing type
                billing_map = {
                    "before": "Antes del período",
                    "during": "Durante el período",
                    "after": "Después del período"
                }
                billing_item = QTableWidgetItem(billing_map.get(sub.billing_type.value, sub.billing_type.value))
                self.table.setItem(row, 9, billing_item)
                
                # Days before
                days_item = QTableWidgetItem(str(sub.days_before_invoice))
                self.table.setItem(row, 10, days_item)
                
                # Last payment
                if sub.last_payment_date:
                    last_pay_item = QTableWidgetItem(sub.last_payment_date.strftime("%d/%m/%Y"))
                else:
                    last_pay_item = QTableWidgetItem("-")
                self.table.setItem(row, 11, last_pay_item)
                
                # Notes
                notes_item = QTableWidgetItem(sub.notes or "-")
                self.table.setItem(row, 12, notes_item)
            
            # Update statistics
            self.active_subs_label.setText(f"<b>Suscripciones Activas:</b> {active_count}")
            self.total_value_label.setText(f"<b>Valor Total Mensual:</b> S/ {total_monthly_value:.2f}")
            self.total_subs_label.setText(f"<b>Total Histórico:</b> {len(subscriptions)}")
            
        except Exception as e:
            logger.error(f"Error loading subscription history: {e}")
            QMessageBox.critical(self, "Error", f"Error al cargar historial: {str(e)}")
    
    def show_subscription_details(self, item):
        """Show detailed information for selected subscription"""
        row = item.row()
        sub_id = int(self.table.item(row, 0).text())
        
        sub = self.db.query(Subscription).filter(Subscription.id == sub_id).first()
        if sub:
            # Calculate payment statistics
            total_paid = sum(p.amount for p in sub.payments if p.status.value == 'paid')
            pending = sum(p.amount for p in sub.payments if p.status.value == 'pending')
            
            details = f"""
<b>Suscripción #{sub.id}</b>
<b>Cliente:</b> {sub.client.business_name}
<b>Plan:</b> {sub.plan.name}

<b>Período Actual:</b>
- Inicio: {sub.start_date.strftime('%d/%m/%Y')}
- Fin: {sub.end_date.strftime('%d/%m/%Y')}
- Estado: {sub.status.value.upper()}
- Días restantes: {sub.days_until_expiry}

<b>Configuración de Cobro:</b>
- Tipo: {sub.billing_type.value}
- Días antes/después: {sub.days_before_invoice}
- Día específico del mes: {sub.billing_day or 'No configurado'}
- Prorrateo: {'Sí' if sub.prorate_enabled else 'No'}
- Auto-renovación: {'Sí' if sub.auto_renew else 'No'}

<b>Información Financiera:</b>
- Precio del plan: S/ {sub.plan.total:.2f}
- Precio personalizado: S/ {sub.custom_price:.2f if sub.custom_price else 'No'}
- Descuento: {f'{sub.discount_percentage}% - {sub.discount_reason}' if sub.discount_percentage else 'Sin descuento'}
- Precio final: S/ {sub.actual_price:.2f}

<b>Historial de Pagos:</b>
- Total pagado: S/ {total_paid:.2f}
- Pendiente: S/ {pending:.2f}
- Último pago: {sub.last_payment_date.strftime('%d/%m/%Y') if sub.last_payment_date else 'Sin pagos'}
- Monto último pago: S/ {sub.last_payment_amount:.2f if sub.last_payment_amount else 0:.2f}

<b>Información Adicional:</b>
- Notas: {sub.notes or 'Sin notas'}
- Creada: {sub.created_at.strftime('%d/%m/%Y %H:%M')}
- Actualizada: {sub.updated_at.strftime('%d/%m/%Y %H:%M')}
{f'- Cancelada: {sub.cancelled_at.strftime("%d/%m/%Y")} - {sub.cancellation_reason}' if sub.cancelled_at else ''}
            """
            self.details_text.setHtml(details.strip())
    
    def export_history(self):
        """Export subscription history"""
        QMessageBox.information(self, "Exportar", "Función de exportación en desarrollo")
    
    def __del__(self):
        """Close database session"""
        if hasattr(self, 'db'):
            self.db.close()
