"""
Change Plan Dialog
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QComboBox, 
    QGroupBox, QCheckBox, QPushButton, QLabel
)
from PyQt6.QtCore import Qt
from controllers.plan_controller import PlanController
from config.settings import DEFAULT_CURRENCY
import logging

logger = logging.getLogger(__name__)

class ChangePlanDialog(QDialog):
    """Dialog for changing subscription plan"""
    
    def __init__(self, parent=None, subscription=None):
        super().__init__(parent)
        self.subscription = subscription
        self.plan_controller = PlanController()
        self.setup_ui()
        
    def setup_ui(self):
        """Setup dialog UI"""
        self.setWindowTitle("Cambiar Plan de Suscripción")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout()
        
        # Current plan info
        current_group = QGroupBox("Plan Actual")
        current_layout = QFormLayout()
        
        current_layout.addRow("Cliente:", QLabel(self.subscription.client.display_name))
        current_layout.addRow("Plan:", QLabel(self.subscription.plan.name))
        current_layout.addRow("Precio:", QLabel(f"{DEFAULT_CURRENCY} {self.subscription.actual_price:.2f}"))
        current_layout.addRow("Vencimiento:", QLabel(self.subscription.end_date.strftime("%d/%m/%Y")))
        
        current_group.setLayout(current_layout)
        layout.addWidget(current_group)
        
        # New plan selection
        new_group = QGroupBox("Nuevo Plan")
        new_layout = QFormLayout()
        
        self.plan_combo = QComboBox()
        plans = self.plan_controller.get_all_plans(active_only=True)
        for plan in plans:
            if plan.id != self.subscription.plan_id:  # Exclude current plan
                self.plan_combo.addItem(
                    f"{plan.name} - {DEFAULT_CURRENCY} {plan.total:.2f}", 
                    plan.id
                )
        self.plan_combo.currentIndexChanged.connect(self.calculate_prorate)
        new_layout.addRow("Seleccionar Plan:", self.plan_combo)
        
        # Prorate option
        self.prorate_check = QCheckBox("Aplicar prorrateo")
        self.prorate_check.setChecked(self.subscription.prorate_enabled)
        self.prorate_check.toggled.connect(self.calculate_prorate)
        new_layout.addRow("", self.prorate_check)
        
        # Prorate calculation display
        self.prorate_label = QLabel()
        new_layout.addRow("Ajuste:", self.prorate_label)
        
        new_group.setLayout(new_layout)
        layout.addWidget(new_group)
        
        # Notes
        notes_group = QGroupBox("Información")
        notes_layout = QVBoxLayout()
        
        info_text = (
            "• Si aplica prorrateo y el nuevo plan es más caro, se generará un cobro adicional.\n"
            "• Si aplica prorrateo y el nuevo plan es más barato, se generará un crédito.\n"
            "• El cambio se aplicará inmediatamente.\n"
            "• El historial de pagos anteriores se mantiene sin cambios."
        )
        notes_label = QLabel(info_text)
        notes_label.setWordWrap(True)
        notes_label.setStyleSheet("font-size: 10px; color: #666;")
        notes_layout.addWidget(notes_label)
        
        notes_group.setLayout(notes_layout)
        layout.addWidget(notes_group)
        
        # Buttons
        button_layout = QVBoxLayout()
        
        confirm_button = QPushButton("Confirmar Cambio")
        confirm_button.clicked.connect(self.accept)
        
        cancel_button = QPushButton("Cancelar")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(confirm_button)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # Calculate initial prorate
        if self.plan_combo.count() > 0:
            self.calculate_prorate()
            
    def calculate_prorate(self):
        """Calculate and display prorate amount"""
        if not self.prorate_check.isChecked():
            self.prorate_label.setText("No se aplicará prorrateo")
            return
            
        if self.plan_combo.currentIndex() < 0:
            return
            
        new_plan_id = self.plan_combo.currentData()
        new_plan = self.plan_controller.get_plan_by_id(new_plan_id)
        
        if new_plan:
            # Calculate prorate amount
            prorate_amount = self.subscription.calculate_prorate(new_plan)
            
            if prorate_amount > 0:
                self.prorate_label.setText(
                    f"Cobro adicional: {DEFAULT_CURRENCY} {prorate_amount:.2f}"
                )
                self.prorate_label.setStyleSheet("color: red;")
            elif prorate_amount < 0:
                self.prorate_label.setText(
                    f"Crédito a favor: {DEFAULT_CURRENCY} {abs(prorate_amount):.2f}"
                )
                self.prorate_label.setStyleSheet("color: green;")
            else:
                self.prorate_label.setText("Sin diferencia de precio")
                self.prorate_label.setStyleSheet("color: black;")
                
    def get_data(self):
        """Get selected plan and prorate option"""
        return self.plan_combo.currentData(), self.prorate_check.isChecked()
