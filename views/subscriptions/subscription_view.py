"""
Subscription Management View - Part 1
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QLabel, QMessageBox, QHeaderView,
    QMenu, QDialog, QComboBox, QCheckBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction
from models.base import SessionLocal
from models.subscription import Subscription, SubscriptionStatus, BillingType
from models.payment import Payment, PaymentStatus
from controllers.subscription_controller import SubscriptionController
from controllers.client_controller import ClientController
from controllers.plan_controller import PlanController
from config.settings import DEFAULT_CURRENCY
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
import logging
import json

logger = logging.getLogger(__name__)

class SubscriptionView(QWidget):
    """Subscription management view"""
    
    subscription_updated = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.controller = SubscriptionController()
        self.client_controller = ClientController()
        self.plan_controller = PlanController()
        self.setup_ui()
        self.load_subscriptions()
        
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Gestión de Suscripciones")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Filter combo
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Todas", "Activas", "Pausadas", "Canceladas", "Vencidas"])
        self.filter_combo.currentTextChanged.connect(self.filter_subscriptions)
        header_layout.addWidget(QLabel("Filtrar:"))
        header_layout.addWidget(self.filter_combo)
        
        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar por cliente o plan...")
        self.search_input.setMaximumWidth(300)
        self.search_input.textChanged.connect(self.search_subscriptions)
        header_layout.addWidget(self.search_input)
        
        # Add button
        add_button = QPushButton("➕ Nueva Suscripción")
        add_button.clicked.connect(self.show_add_dialog)
        header_layout.addWidget(add_button)
        
        layout.addLayout(header_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setHorizontalHeaderLabels([
            "ID", "Cliente", "Plan", "Precio", "Inicio", "Fin", 
            "Estado", "Último Pago", "Monto", "Auto-Renovar", "Notas"
        ])
        
        # Configure table
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        
        # Hide ID column
        self.table.setColumnHidden(0, True)
        
        # Set column widths
        self.table.setColumnWidth(1, 180)  # Cliente
        self.table.setColumnWidth(2, 150)  # Plan
        self.table.setColumnWidth(3, 100)  # Fecha Inicio
        self.table.setColumnWidth(4, 100)  # Fecha Fin
        self.table.setColumnWidth(5, 100)  # Precio
        self.table.setColumnWidth(6, 100)  # Próx. Cobro
        self.table.setColumnWidth(7, 80)   # Día Ciclo
        self.table.setColumnWidth(8, 100)  # Estado
        self.table.setColumnWidth(9, 120)  # Auto-Renovación
        self.table.setColumnWidth(10, 100) # Días Restantes
        
        # Context menu
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        
        # Double click to edit
        self.table.itemDoubleClicked.connect(self.edit_subscription)
        
        layout.addWidget(self.table)
        
        # Summary
        self.summary_label = QLabel()
        layout.addWidget(self.summary_label)
        
        self.setLayout(layout)
        
    def load_subscriptions(self):
        """Load subscriptions from database"""
        try:
            subscriptions = self.controller.get_all_subscriptions()
            self.populate_table(subscriptions)
            self.update_summary(subscriptions)
        except Exception as e:
            logger.error(f"Error loading subscriptions: {e}")
            QMessageBox.critical(self, "Error", f"Error al cargar suscripciones: {str(e)}")
            
    def populate_table(self, subscriptions):
        """Populate table with subscriptions"""
        self.table.setRowCount(len(subscriptions))
        
        for row, sub in enumerate(subscriptions):
            # ID
            self.table.setItem(row, 0, QTableWidgetItem(str(sub.id)))
            
            # Client
            self.table.setItem(row, 1, QTableWidgetItem(sub.client.display_name))
            
            # Plan
            self.table.setItem(row, 2, QTableWidgetItem(sub.plan.name))
            
            # Price
            price_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {sub.actual_price:.2f}")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row, 3, price_item)
            
            # Start date
            self.table.setItem(row, 4, QTableWidgetItem(sub.start_date.strftime("%d/%m/%Y")))
            
            # End date
            self.table.setItem(row, 5, QTableWidgetItem(sub.end_date.strftime("%d/%m/%Y")))
            
            # Status with color
            status_item = QTableWidgetItem(self._get_status_text(sub.status))
            if sub.status == SubscriptionStatus.ACTIVE:
                status_item.setForeground(Qt.GlobalColor.green)
            elif sub.status == SubscriptionStatus.EXPIRED:
                status_item.setForeground(Qt.GlobalColor.red)
            elif sub.status == SubscriptionStatus.PAUSED:
                status_item.setForeground(Qt.GlobalColor.yellow)
            else:
                status_item.setForeground(Qt.GlobalColor.darkGray)
            self.table.setItem(row, 6, status_item)
            
            # Last payment date
            if sub.last_payment_date:
                last_pay_item = QTableWidgetItem(sub.last_payment_date.strftime("%d/%m/%Y"))
                last_pay_item.setForeground(Qt.GlobalColor.blue)
            else:
                last_pay_item = QTableWidgetItem("-")
            self.table.setItem(row, 7, last_pay_item)
            
            # Last payment amount
            if sub.last_payment_amount:
                amount_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {sub.last_payment_amount:.2f}")
                amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                amount_item.setForeground(Qt.GlobalColor.blue)
            else:
                amount_item = QTableWidgetItem("-")
                amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row, 8, amount_item)
            
            # Auto-renew
            auto_renew = QTableWidgetItem("Sí" if sub.auto_renew else "No")
            self.table.setItem(row, 9, auto_renew)
            
            # Notes
            self.table.setItem(row, 10, QTableWidgetItem(sub.notes or "-"))
            
    def _get_status_text(self, status):
        """Get status text in Spanish"""
        status_map = {
            SubscriptionStatus.ACTIVE: "Activa",
            SubscriptionStatus.PAUSED: "Pausada",
            SubscriptionStatus.CANCELLED: "Cancelada",
            SubscriptionStatus.EXPIRED: "Vencida"
        }
        return status_map.get(status, status.value)
        
    def _get_status_color(self, status):
        """Get status color"""
        color_map = {
            SubscriptionStatus.ACTIVE: QColor(144, 238, 144),      # Light green
            SubscriptionStatus.PAUSED: QColor(255, 255, 224),      # Light yellow
            SubscriptionStatus.CANCELLED: QColor(255, 182, 193),   # Light red
            SubscriptionStatus.EXPIRED: QColor(211, 211, 211)      # Light gray
        }
        return QBrush(color_map.get(status, QColor(255, 255, 255)))
        
    def update_summary(self, subscriptions):
        """Update summary label"""
        total = len(subscriptions)
        active = sum(1 for s in subscriptions if s.status == SubscriptionStatus.ACTIVE)
        paused = sum(1 for s in subscriptions if s.status == SubscriptionStatus.PAUSED)
        cancelled = sum(1 for s in subscriptions if s.status == SubscriptionStatus.CANCELLED)
        expired = sum(1 for s in subscriptions if s.status == SubscriptionStatus.EXPIRED)
        
        # Calculate MRR (Monthly Recurring Revenue)
        mrr = sum(s.actual_price for s in subscriptions if s.status == SubscriptionStatus.ACTIVE)
        
        self.summary_label.setText(
            f"Total: {total} | Activas: {active} | Pausadas: {paused} | "
            f"Canceladas: {cancelled} | Vencidas: {expired} | "
            f"MRR: {DEFAULT_CURRENCY} {mrr:.2f}"
        )
        
    def filter_subscriptions(self, filter_text):
        """Filter subscriptions by status"""
        try:
            if filter_text == "Todas":
                subscriptions = self.controller.get_all_subscriptions()
            elif filter_text == "Activas":
                subscriptions = self.controller.get_subscriptions_by_status(SubscriptionStatus.ACTIVE)
            elif filter_text == "Pausadas":
                subscriptions = self.controller.get_subscriptions_by_status(SubscriptionStatus.PAUSED)
            elif filter_text == "Canceladas":
                subscriptions = self.controller.get_subscriptions_by_status(SubscriptionStatus.CANCELLED)
            elif filter_text == "Vencidas":
                subscriptions = self.controller.get_subscriptions_by_status(SubscriptionStatus.EXPIRED)
            else:
                subscriptions = self.controller.get_all_subscriptions()
                
            self.populate_table(subscriptions)
            self.update_summary(subscriptions)
        except Exception as e:
            logger.error(f"Error filtering subscriptions: {e}")
            
    def search_subscriptions(self):
        """Search subscriptions"""
        search_text = self.search_input.text().lower()
        
        for row in range(self.table.rowCount()):
            match = False
            # Search in client and plan columns
            for col in [1, 2]:
                item = self.table.item(row, col)
                if item and search_text in item.text().lower():
                    match = True
                    break
            self.table.setRowHidden(row, not match)
            
    def show_context_menu(self, position):
        """Show context menu"""
        if not self.table.selectedItems():
            return
            
        menu = QMenu()
        
        # Get selected subscription
        row = self.table.currentRow()
        subscription_id = int(self.table.item(row, 0).text())
        subscription = self.controller.get_subscription_by_id(subscription_id)
        
        # Actions
        edit_action = QAction("✏️ Editar", self)
        edit_action.triggered.connect(lambda: self.edit_subscription())
        menu.addAction(edit_action)
        
        menu.addSeparator()
        
        # Payment actions
        generate_payment_action = QAction("💰 Generar Pago", self)
        generate_payment_action.triggered.connect(lambda: self.generate_payment(subscription))
        menu.addAction(generate_payment_action)
        
        view_payments_action = QAction("📋 Ver Pagos", self)
        view_payments_action.triggered.connect(lambda: self.view_payments(subscription))
        menu.addAction(view_payments_action)
        
        menu.addSeparator()
        
        # Status actions
        if subscription.status == SubscriptionStatus.ACTIVE:
            pause_action = QAction("⏸️ Pausar", self)
            pause_action.triggered.connect(lambda: self.change_status(subscription, SubscriptionStatus.PAUSED))
            menu.addAction(pause_action)
        elif subscription.status == SubscriptionStatus.PAUSED:
            resume_action = QAction("▶️ Reanudar", self)
            resume_action.triggered.connect(lambda: self.change_status(subscription, SubscriptionStatus.ACTIVE))
            menu.addAction(resume_action)
            
        if subscription.status != SubscriptionStatus.CANCELLED:
            cancel_action = QAction("❌ Cancelar", self)
            cancel_action.triggered.connect(lambda: self.cancel_subscription(subscription))
            menu.addAction(cancel_action)
            
        # Renew action for expired subscriptions
        if subscription.status == SubscriptionStatus.EXPIRED:
            renew_action = QAction("🔄 Renovar", self)
            renew_action.triggered.connect(lambda: self.renew_subscription(subscription))
            menu.addAction(renew_action)
            
        menu.addSeparator()
        
        # Change plan
        change_plan_action = QAction("🔄 Cambiar Plan", self)
        change_plan_action.triggered.connect(lambda: self.show_change_plan_dialog(subscription))
        menu.addAction(change_plan_action)
        
        menu.addSeparator()
        
        delete_action = QAction("🗑️ Eliminar", self)
        delete_action.triggered.connect(lambda: self.delete_subscription(subscription))
        menu.addAction(delete_action)
        
        menu.exec(self.table.mapToGlobal(position))
        
    def show_add_dialog(self):
        """Show add subscription dialog"""
        from .subscription_dialog import SubscriptionDialog
        dialog = SubscriptionDialog(self)
        if dialog.exec():
            subscription_data = dialog.get_data()
            try:
                self.controller.create_subscription(subscription_data)
                self.load_subscriptions()
                QMessageBox.information(self, "Éxito", 
                    "Suscripción creada exitosamente.\n"
                    "Se ha generado el primer pago pendiente.")
            except Exception as e:
                logger.error(f"Error creating subscription: {e}")
                QMessageBox.critical(self, "Error", f"Error al crear suscripción: {str(e)}")
                
    def edit_subscription(self):
        """Edit selected subscription"""
        if not self.table.selectedItems():
            return
            
        row = self.table.currentRow()
        subscription_id = int(self.table.item(row, 0).text())
        subscription = self.controller.get_subscription_by_id(subscription_id)
        
        if subscription:
            from .subscription_dialog import SubscriptionDialog
            dialog = SubscriptionDialog(self, subscription)
            if dialog.exec():
                subscription_data = dialog.get_data()
                try:
                    self.controller.update_subscription(subscription_id, subscription_data)
                    self.load_subscriptions()
                    QMessageBox.information(self, "Éxito", "Suscripción actualizada exitosamente")
                except Exception as e:
                    logger.error(f"Error updating subscription: {e}")
                    QMessageBox.critical(self, "Error", f"Error al actualizar suscripción: {str(e)}")
                    
    def generate_payment(self, subscription):
        """Generate payment for subscription"""
        try:
            payment = self.controller.generate_payment(subscription.id)
            if payment:
                QMessageBox.information(self, "Éxito", 
                    f"Pago generado exitosamente.\n"
                    f"Monto: {DEFAULT_CURRENCY} {payment.amount:.2f}\n"
                    f"Vencimiento: {payment.due_date.strftime('%d/%m/%Y')}")
            else:
                QMessageBox.warning(self, "Advertencia", 
                    "No se pudo generar el pago. Verifique la configuración.")
        except Exception as e:
            logger.error(f"Error generating payment: {e}")
            QMessageBox.critical(self, "Error", f"Error al generar pago: {str(e)}")
            
    def view_payments(self, subscription):
        """View subscription payments with detailed history"""
        # Create dialog
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Historial de Pagos - {subscription.client.display_name}")
        dialog.setMinimumSize(1100, 600)
        
        layout = QVBoxLayout()
        
        # Header info
        header_layout = QHBoxLayout()
        header_layout.addWidget(QLabel(f"<b>Cliente:</b> {subscription.client.display_name}"))
        header_layout.addWidget(QLabel(f"<b>Plan:</b> {subscription.plan.name}"))
        header_layout.addWidget(QLabel(f"<b>Precio:</b> {DEFAULT_CURRENCY} {subscription.actual_price:.2f}"))
        
        # Subscription status
        status_label = QLabel(f"<b>Estado:</b> {subscription.status.value}")
        if subscription.status == SubscriptionStatus.ACTIVE:
            status_label.setStyleSheet("color: green;")
        elif subscription.status == SubscriptionStatus.EXPIRED:
            status_label.setStyleSheet("color: red;")
        header_layout.addWidget(status_label)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Period info
        period_layout = QHBoxLayout()
        period_layout.addWidget(QLabel(f"<b>Período:</b> {subscription.start_date.strftime('%d/%m/%Y')} - {subscription.end_date.strftime('%d/%m/%Y')}"))
        from datetime import date
        days_left = (subscription.end_date - date.today()).days
        if days_left > 0:
            period_layout.addWidget(QLabel(f"<b>Días restantes:</b> {days_left}"))
        else:
            period_layout.addWidget(QLabel(f"<b style='color: red;'>Vencida hace {abs(days_left)} días</b>"))
        period_layout.addStretch()
        layout.addLayout(period_layout)
        
        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(line)
        
        # Payments table
        table = QTableWidget()
        table.setColumnCount(11)
        table.setHorizontalHeaderLabels([
            "N°", "Fecha Venc.", "Fecha Pago", "Días Atraso", "Monto", 
            "Estado", "Método", "Cuenta", "Referencia", "Comprobante", "Notas"
        ])
        table.horizontalHeader().setStretchLastSection(True)
        table.setAlternatingRowColors(True)
        table.setSortingEnabled(True)
        
        # Configure column widths
        table.setColumnWidth(0, 40)   # N°
        table.setColumnWidth(1, 90)   # Fecha Venc
        table.setColumnWidth(2, 90)   # Fecha Pago
        table.setColumnWidth(3, 90)   # Días Atraso
        table.setColumnWidth(4, 90)   # Monto
        table.setColumnWidth(5, 80)   # Estado
        table.setColumnWidth(6, 100)  # Método
        table.setColumnWidth(7, 120)  # Cuenta
        table.setColumnWidth(8, 100)  # Referencia
        table.setColumnWidth(9, 100)  # Comprobante
        
        # Load payments
        payments = sorted(subscription.payments, key=lambda p: p.due_date)
        table.setRowCount(len(payments))
        
        today = date.today()
        for row, payment in enumerate(payments):
            # Number
            table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            
            # Due date
            due_item = QTableWidgetItem(payment.due_date.strftime("%d/%m/%Y"))
            table.setItem(row, 1, due_item)
            
            # Payment date
            if payment.payment_date:
                pay_date_item = QTableWidgetItem(payment.payment_date.strftime("%d/%m/%Y"))
                table.setItem(row, 2, pay_date_item)
                
                # Days late/early
                days_diff = (payment.payment_date - payment.due_date).days
                if days_diff > 0:
                    late_item = QTableWidgetItem(f"{days_diff} días tarde")
                    late_item.setForeground(Qt.GlobalColor.red)
                elif days_diff < 0:
                    late_item = QTableWidgetItem(f"{abs(days_diff)} días antes")
                    late_item.setForeground(Qt.GlobalColor.darkGreen)
                else:
                    late_item = QTableWidgetItem("A tiempo")
                    late_item.setForeground(Qt.GlobalColor.green)
                table.setItem(row, 3, late_item)
            else:
                table.setItem(row, 2, QTableWidgetItem("-"))
                
                # Days overdue if pending
                if payment.status in [PaymentStatus.PENDING, PaymentStatus.OVERDUE]:
                    days_overdue = (today - payment.due_date).days
                    if days_overdue > 0:
                        overdue_item = QTableWidgetItem(f"{days_overdue} días vencido")
                        overdue_item.setForeground(Qt.GlobalColor.red)
                        overdue_item.setBackground(Qt.GlobalColor.yellow)
                        table.setItem(row, 3, overdue_item)
                    else:
                        days_until = abs(days_overdue)
                        table.setItem(row, 3, QTableWidgetItem(f"Vence en {days_until} días"))
                else:
                    table.setItem(row, 3, QTableWidgetItem("-"))
            
            # Amount
            amount_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {payment.amount:.2f}")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 4, amount_item)
            
            # Status with color
            status_item = QTableWidgetItem(payment.status.value)
            if payment.status == PaymentStatus.PAID:
                status_item.setForeground(Qt.GlobalColor.white)
                status_item.setBackground(Qt.GlobalColor.darkGreen)
            elif payment.status == PaymentStatus.OVERDUE:
                status_item.setForeground(Qt.GlobalColor.white)
                status_item.setBackground(Qt.GlobalColor.red)
            elif payment.status == PaymentStatus.PENDING:
                status_item.setForeground(Qt.GlobalColor.black)
                status_item.setBackground(Qt.GlobalColor.yellow)
            else:
                status_item.setForeground(Qt.GlobalColor.darkGray)
            table.setItem(row, 5, status_item)
            
            # Payment method
            table.setItem(row, 6, QTableWidgetItem(payment.payment_method.name if payment.payment_method else "-"))
            
            # Bank account
            table.setItem(row, 7, QTableWidgetItem(payment.bank_account.name if payment.bank_account else "-"))
            
            # Reference
            ref_item = QTableWidgetItem(payment.reference or "-")
            if payment.reference:
                ref_item.setForeground(Qt.GlobalColor.blue)
            table.setItem(row, 8, ref_item)
            
            # Invoice/Receipt
            if payment.invoiced:
                doc_item = QTableWidgetItem(payment.document_number or "Facturado")
                doc_item.setForeground(Qt.GlobalColor.blue)
            elif payment.receipted:
                doc_item = QTableWidgetItem(payment.document_number or "Con Boleta")
                doc_item.setForeground(Qt.GlobalColor.darkBlue)
            else:
                doc_item = QTableWidgetItem("-")
            table.setItem(row, 9, doc_item)
            
            # Notes
            table.setItem(row, 10, QTableWidgetItem(payment.notes or "-"))
        
        layout.addWidget(table)
        
        # Summary section
        summary_frame = QFrame()
        summary_frame.setFrameStyle(QFrame.Shape.Box)
        summary_layout = QHBoxLayout()
        
        # Calculate totals
        total_paid = sum(p.amount for p in payments if p.status == PaymentStatus.PAID)
        total_pending = sum(p.amount for p in payments if p.status == PaymentStatus.PENDING)
        total_overdue = sum(p.amount for p in payments if p.status == PaymentStatus.OVERDUE)
        total_all = sum(p.amount for p in payments)
        
        count_paid = sum(1 for p in payments if p.status == PaymentStatus.PAID)
        count_pending = sum(1 for p in payments if p.status == PaymentStatus.PENDING)
        count_overdue = sum(1 for p in payments if p.status == PaymentStatus.OVERDUE)
        
        summary_text = f"""
        <b>📊 Resumen de Pagos:</b><br>
        ✅ Pagados: {count_paid} ({DEFAULT_CURRENCY} {total_paid:.2f})<br>
        ⏳ Pendientes: {count_pending} ({DEFAULT_CURRENCY} {total_pending:.2f})<br>
        ⚠️ Vencidos: {count_overdue} ({DEFAULT_CURRENCY} {total_overdue:.2f})<br>
        <b>Total: {len(payments)} pagos ({DEFAULT_CURRENCY} {total_all:.2f})</b>
        """
        summary_label = QLabel(summary_text)
        summary_layout.addWidget(summary_label)
        summary_layout.addStretch()
        
        # Action buttons
        export_button = QPushButton("📥 Exportar a Excel")
        export_button.clicked.connect(lambda: QMessageBox.information(dialog, "Exportar", "Función de exportación en desarrollo"))
        summary_layout.addWidget(export_button)
        
        summary_frame.setLayout(summary_layout)
        layout.addWidget(summary_frame)
        
        # Close button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        close_button = QPushButton("Cerrar")
        close_button.clicked.connect(dialog.close)
        button_layout.addWidget(close_button)
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        dialog.exec()
            
    def change_status(self, subscription, new_status):
        """Change subscription status"""
        try:
            reason = None
            if new_status == SubscriptionStatus.PAUSED:
                reason = "Pausada por el usuario"
            elif new_status == SubscriptionStatus.ACTIVE:
                reason = "Reactivada por el usuario"
                
            self.controller.change_subscription_status(subscription.id, new_status, reason)
            self.load_subscriptions()
            QMessageBox.information(self, "Éxito", 
                f"Estado cambiado a {self._get_status_text(new_status)}")
        except Exception as e:
            logger.error(f"Error changing status: {e}")
            QMessageBox.critical(self, "Error", f"Error al cambiar estado: {str(e)}")
            
    def cancel_subscription(self, subscription):
        """Cancel subscription"""
        reason, ok = QMessageBox.getText(self, "Cancelar Suscripción",
            f"¿Por qué desea cancelar la suscripción de {subscription.client.display_name}?")
            
        if ok and reason:
            try:
                self.controller.cancel_subscription(subscription.id, reason)
                self.load_subscriptions()
                QMessageBox.information(self, "Éxito", "Suscripción cancelada exitosamente")
            except Exception as e:
                logger.error(f"Error cancelling subscription: {e}")
                QMessageBox.critical(self, "Error", f"Error al cancelar suscripción: {str(e)}")
                
    def renew_subscription(self, subscription):
        """Renew expired subscription"""
        reply = QMessageBox.question(self, "Renovar Suscripción",
            f"¿Desea renovar la suscripción de {subscription.client.display_name}?\n"
            f"Plan: {subscription.plan.name}\n"
            f"Precio: {DEFAULT_CURRENCY} {subscription.actual_price:.2f}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
        if reply == QMessageBox.StandardButton.Yes:
            try:
                payment = self.controller.renew_subscription(subscription.id)
                self.load_subscriptions()
                if payment:
                    QMessageBox.information(self, "Éxito", 
                        f"Suscripción renovada exitosamente.\n"
                        f"Se generó un pago pendiente por {DEFAULT_CURRENCY} {payment.amount:.2f}")
            except Exception as e:
                logger.error(f"Error renewing subscription: {e}")
                QMessageBox.critical(self, "Error", f"Error al renovar suscripción: {str(e)}")
                
    def show_change_plan_dialog(self, subscription):
        """Show change plan dialog"""
        from .change_plan_dialog import ChangePlanDialog
        dialog = ChangePlanDialog(self, subscription)
        if dialog.exec():
            new_plan_id, prorate = dialog.get_data()
            try:
                result = self.controller.change_plan(subscription.id, new_plan_id, prorate)
                self.load_subscriptions()
                
                message = "Plan cambiado exitosamente."
                if result.get('prorate_amount'):
                    if result['prorate_amount'] > 0:
                        message += f"\nSe generó un cobro adicional de {DEFAULT_CURRENCY} {result['prorate_amount']:.2f}"
                    else:
                        message += f"\nSe generó un crédito de {DEFAULT_CURRENCY} {abs(result['prorate_amount']):.2f}"
                        
                QMessageBox.information(self, "Éxito", message)
            except Exception as e:
                logger.error(f"Error changing plan: {e}")
                QMessageBox.critical(self, "Error", f"Error al cambiar plan: {str(e)}")
                
    def delete_subscription(self, subscription):
        """Delete subscription"""
        reply = QMessageBox.question(self, "Eliminar Suscripción",
            f"¿Está seguro de eliminar la suscripción de {subscription.client.display_name}?\n"
            f"Se eliminarán también todos los pagos asociados.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.controller.delete_subscription(subscription.id)
                self.load_subscriptions()
                QMessageBox.information(self, "Éxito", "Suscripción eliminada exitosamente")
            except Exception as e:
                logger.error(f"Error deleting subscription: {e}")
                QMessageBox.critical(self, "Error", f"Error al eliminar suscripción: {str(e)}")
                
    def refresh(self):
        """Refresh the view"""
        self.load_subscriptions()
