"""
Subscription Dialog
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox, 
    QGroupBox, QDateEdit, QSpinBox, QCheckBox, QRadioButton, 
    QButtonGroup, QTabWidget, QScrollArea, QDoubleSpinBox,
    QLineEdit, QTextEdit, QPushButton, QLabel, QWidget
)
from PyQt6.QtCore import Qt, QDate
from models.subscription import BillingType
from controllers.client_controller import ClientController
from controllers.plan_controller import PlanController
from config.settings import DEFAULT_CURRENCY
from dateutil.relativedelta import relativedelta
import logging

logger = logging.getLogger(__name__)

class SubscriptionDialog(QDialog):
    """Dialog for adding/editing subscriptions"""
    
    def __init__(self, parent=None, subscription=None):
        super().__init__(parent)
        self.subscription = subscription
        self.client_controller = ClientController()
        self.plan_controller = PlanController()
        self.setup_ui()
        if subscription:
            self.load_subscription_data()
            
    def setup_ui(self):
        """Setup dialog UI"""
        self.setWindowTitle("Agregar Suscripción" if not self.subscription else "Editar Suscripción")
        self.setMinimumWidth(700)
        self.setMinimumHeight(600)
        
        # Main layout with scroll area
        main_layout = QVBoxLayout()
        
        # Create scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        # Container widget for scroll area
        container = QWidget()
        layout = QVBoxLayout(container)
        
        # Tab widget for organized sections
        tabs = QTabWidget()
        
        # Basic Info Tab
        basic_tab = QWidget()
        basic_layout = QVBoxLayout()
        
        # Client and Plan group
        basic_group = QGroupBox("Información Básica")
        basic_form = QFormLayout()
        
        # Client combo
        self.client_combo = QComboBox()
        clients = self.client_controller.get_all_clients(active_only=True)
        for client in clients:
            self.client_combo.addItem(
                f"{client.display_name} ({client.document_number})", 
                client.id
            )
        basic_form.addRow("Cliente: *", self.client_combo)
        
        # Plan combo
        self.plan_combo = QComboBox()
        plans = self.plan_controller.get_all_plans(active_only=True)
        for plan in plans:
            self.plan_combo.addItem(
                f"{plan.name} - {DEFAULT_CURRENCY} {plan.total:.2f}", 
                plan.id
            )
        self.plan_combo.currentIndexChanged.connect(self.on_plan_changed)
        basic_form.addRow("Plan: *", self.plan_combo)
        
        # Custom price
        price_layout = QHBoxLayout()
        self.custom_price_check = QCheckBox("Precio personalizado")
        self.custom_price_check.toggled.connect(self.on_custom_price_toggle)
        price_layout.addWidget(self.custom_price_check)
        
        self.custom_price_input = QDoubleSpinBox()
        self.custom_price_input.setPrefix(f"{DEFAULT_CURRENCY} ")
        self.custom_price_input.setMinimum(0.01)
        self.custom_price_input.setMaximum(999999.99)
        self.custom_price_input.setDecimals(2)
        self.custom_price_input.setEnabled(False)
        price_layout.addWidget(self.custom_price_input)
        
        basic_form.addRow("", price_layout)
        
        # Discount
        self.discount_check = QCheckBox("Aplicar descuento")
        self.discount_check.toggled.connect(self.on_discount_toggle)
        basic_form.addRow("", self.discount_check)
        
        discount_layout = QHBoxLayout()
        self.discount_input = QDoubleSpinBox()
        self.discount_input.setSuffix(" %")
        self.discount_input.setMinimum(0)
        self.discount_input.setMaximum(100)
        self.discount_input.setDecimals(1)
        self.discount_input.setEnabled(False)
        discount_layout.addWidget(self.discount_input)
        
        self.discount_reason_input = QLineEdit()
        self.discount_reason_input.setPlaceholderText("Motivo del descuento")
        self.discount_reason_input.setEnabled(False)
        discount_layout.addWidget(self.discount_reason_input)
        
        basic_form.addRow("Descuento:", discount_layout)
        
        basic_group.setLayout(basic_form)
        basic_layout.addWidget(basic_group)
        
        # Dates group
        dates_group = QGroupBox("Fechas")
        dates_form = QFormLayout()
        
        self.start_date_input = QDateEdit()
        self.start_date_input.setCalendarPopup(True)
        self.start_date_input.setDate(QDate.currentDate())
        self.start_date_input.dateChanged.connect(self.calculate_end_date)
        dates_form.addRow("Fecha Inicio: *", self.start_date_input)
        
        self.end_date_input = QDateEdit()
        self.end_date_input.setCalendarPopup(True)
        self.end_date_input.setDate(QDate.currentDate().addMonths(1))
        dates_form.addRow("Fecha Fin: *", self.end_date_input)
        
        dates_group.setLayout(dates_form)
        basic_layout.addWidget(dates_group)
        
        basic_layout.addStretch()
        basic_tab.setLayout(basic_layout)
        tabs.addTab(basic_tab, "Información Básica")
        
        # Advanced Configuration Tab
        advanced_tab = QWidget()
        advanced_layout = QVBoxLayout()
        
        # Billing configuration group
        billing_group = QGroupBox("Configuración de Facturación")
        billing_form = QFormLayout()
        
        # Days before invoice
        self.days_before_input = QSpinBox()
        self.days_before_input.setMinimum(0)
        self.days_before_input.setMaximum(30)
        self.days_before_input.setValue(10)
        billing_form.addRow("Días antes para generar recibo:", self.days_before_input)
        
        # Billing type
        billing_type_layout = QVBoxLayout()
        self.billing_type_group = QButtonGroup()
        
        self.billing_before_radio = QRadioButton("Antes del período")
        self.billing_before_radio.setChecked(True)
        self.billing_type_group.addButton(self.billing_before_radio, 0)
        billing_type_layout.addWidget(self.billing_before_radio)
        
        self.billing_during_radio = QRadioButton("Durante el período")
        self.billing_type_group.addButton(self.billing_during_radio, 1)
        billing_type_layout.addWidget(self.billing_during_radio)
        
        self.billing_after_radio = QRadioButton("Después del período")
        self.billing_type_group.addButton(self.billing_after_radio, 2)
        billing_type_layout.addWidget(self.billing_after_radio)
        
        billing_form.addRow("Momento de cobro:", billing_type_layout)
        
        # Prorate
        self.prorate_check = QCheckBox("Habilitar prorrateo para cambios de plan")
        billing_form.addRow("", self.prorate_check)
        
        # Billing day
        billing_day_layout = QHBoxLayout()
        self.billing_day_check = QCheckBox("Día específico del mes para facturar:")
        self.billing_day_check.toggled.connect(self.on_billing_day_toggle)
        billing_day_layout.addWidget(self.billing_day_check)
        
        self.billing_day_input = QSpinBox()
        self.billing_day_input.setMinimum(1)
        self.billing_day_input.setMaximum(31)
        self.billing_day_input.setValue(1)
        self.billing_day_input.setEnabled(False)
        billing_day_layout.addWidget(self.billing_day_input)
        
        billing_day_layout.addStretch()
        billing_form.addRow("", billing_day_layout)
        
        billing_group.setLayout(billing_form)
        advanced_layout.addWidget(billing_group)
        
        # Other settings group
        other_group = QGroupBox("Otras Configuraciones")
        other_form = QFormLayout()
        
        self.auto_renew_check = QCheckBox("Renovación automática")
        self.auto_renew_check.setChecked(True)
        other_form.addRow("", self.auto_renew_check)
        
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Notas u observaciones adicionales...")
        self.notes_input.setMaximumHeight(100)
        other_form.addRow("Notas:", self.notes_input)
        
        other_group.setLayout(other_form)
        advanced_layout.addWidget(other_group)
        
        advanced_layout.addStretch()
        advanced_tab.setLayout(advanced_layout)
        tabs.addTab(advanced_tab, "Configuración Avanzada")
        
        layout.addWidget(tabs)
        scroll.setWidget(container)
        main_layout.addWidget(scroll)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_button = QPushButton("Guardar")
        save_button.clicked.connect(self.accept)
        
        cancel_button = QPushButton("Cancelar")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)
        
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        
        # Initialize with plan if available
        if self.plan_combo.count() > 0:
            self.on_plan_changed()
            
    def on_plan_changed(self):
        """Handle plan change"""
        if self.plan_combo.currentIndex() >= 0:
            plan_id = self.plan_combo.currentData()
            plan = self.plan_controller.get_plan_by_id(plan_id)
            if plan:
                # Update custom price if not checked
                if not self.custom_price_check.isChecked():
                    self.custom_price_input.setValue(plan.total)
                # Calculate end date
                self.calculate_end_date()
                
    def on_custom_price_toggle(self, checked):
        """Handle custom price toggle"""
        self.custom_price_input.setEnabled(checked)
        if not checked and self.plan_combo.currentIndex() >= 0:
            # Reset to plan price
            plan_id = self.plan_combo.currentData()
            plan = self.plan_controller.get_plan_by_id(plan_id)
            if plan:
                self.custom_price_input.setValue(plan.total)
                
    def on_discount_toggle(self, checked):
        """Handle discount toggle"""
        self.discount_input.setEnabled(checked)
        self.discount_reason_input.setEnabled(checked)
        
    def on_billing_day_toggle(self, checked):
        """Handle billing day toggle"""
        self.billing_day_input.setEnabled(checked)
        
    def calculate_end_date(self):
        """Calculate end date based on plan duration"""
        if self.plan_combo.currentIndex() >= 0:
            plan_id = self.plan_combo.currentData()
            plan = self.plan_controller.get_plan_by_id(plan_id)
            if plan:
                start_date = self.start_date_input.date().toPyDate()
                delta = plan.get_relativedelta()
                end_date = start_date + delta
                self.end_date_input.setDate(QDate(end_date))
                
    def load_subscription_data(self):
        """Load subscription data into form"""
        # Basic info
        for i in range(self.client_combo.count()):
            if self.client_combo.itemData(i) == self.subscription.client_id:
                self.client_combo.setCurrentIndex(i)
                break
                
        for i in range(self.plan_combo.count()):
            if self.plan_combo.itemData(i) == self.subscription.plan_id:
                self.plan_combo.setCurrentIndex(i)
                break
                
        # Custom price
        if self.subscription.custom_price:
            self.custom_price_check.setChecked(True)
            self.custom_price_input.setValue(self.subscription.custom_price)
            
        # Discount
        if self.subscription.discount_percentage > 0:
            self.discount_check.setChecked(True)
            self.discount_input.setValue(self.subscription.discount_percentage)
            self.discount_reason_input.setText(self.subscription.discount_reason or "")
            
        # Dates
        self.start_date_input.setDate(QDate(self.subscription.start_date))
        self.end_date_input.setDate(QDate(self.subscription.end_date))
        
        # Advanced config
        self.days_before_input.setValue(self.subscription.days_before_invoice)
        
        # Billing type
        if self.subscription.billing_type == BillingType.BEFORE_PERIOD:
            self.billing_before_radio.setChecked(True)
        elif self.subscription.billing_type == BillingType.DURING_PERIOD:
            self.billing_during_radio.setChecked(True)
        elif self.subscription.billing_type == BillingType.AFTER_PERIOD:
            self.billing_after_radio.setChecked(True)
            
        # Prorate
        self.prorate_check.setChecked(self.subscription.prorate_enabled)
        
        # Billing day
        if self.subscription.billing_day:
            self.billing_day_check.setChecked(True)
            self.billing_day_input.setValue(self.subscription.billing_day)
            
        # Other settings
        self.auto_renew_check.setChecked(self.subscription.auto_renew)
        self.notes_input.setPlainText(self.subscription.notes or "")
        
    def get_data(self):
        """Get form data"""
        # Get billing type
        if self.billing_before_radio.isChecked():
            billing_type = BillingType.BEFORE_PERIOD
        elif self.billing_during_radio.isChecked():
            billing_type = BillingType.DURING_PERIOD
        else:
            billing_type = BillingType.AFTER_PERIOD
            
        data = {
            'client_id': self.client_combo.currentData(),
            'plan_id': self.plan_combo.currentData(),
            'start_date': self.start_date_input.date().toPyDate(),
            'end_date': self.end_date_input.date().toPyDate(),
            'custom_price': self.custom_price_input.value() if self.custom_price_check.isChecked() else None,
            'discount_percentage': self.discount_input.value() if self.discount_check.isChecked() else 0,
            'discount_reason': self.discount_reason_input.text() if self.discount_check.isChecked() else None,
            'days_before_invoice': self.days_before_input.value(),
            'billing_type': billing_type,
            'prorate_enabled': self.prorate_check.isChecked(),
            'billing_day': self.billing_day_input.value() if self.billing_day_check.isChecked() else None,
            'auto_renew': self.auto_renew_check.isChecked(),
            'notes': self.notes_input.toPlainText() or None
        }
        
        # Add status if editing
        if self.subscription:
            data['status'] = self.subscription.status
            
        return data
