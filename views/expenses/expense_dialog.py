"""
Expense Dialog for adding/editing expenses
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QComboBox, QTextEdit, QCheckBox, QMessageBox,
    QGroupBox, QDateEdit, QDoubleSpinBox, QLabel
)
from PyQt6.QtCore import Qt, QDate
from models.base import SessionLocal
from models.expense import Expense, ExpenseStatus, ExpenseCategoryType
from models.provider import Provider
from controllers.expense_controller import ExpenseController
from controllers.provider_controller import ProviderController
import logging
from datetime import date

logger = logging.getLogger(__name__)

class ExpenseDialog(QDialog):
    """Dialog for adding/editing expenses"""
    
    def __init__(self, expense=None, parent=None):
        super().__init__(parent)
        self.expense = expense
        self.expense_controller = ExpenseController()
        self.provider_controller = ProviderController()
        self.setup_ui()
        
        if self.expense:
            self.load_expense_data()
    
    def setup_ui(self):
        """Setup the UI"""
        self.setWindowTitle("Nuevo Gasto" if not self.expense else "Editar Gasto")
        self.setModal(True)
        self.resize(600, 700)
        
        layout = QVBoxLayout()
        
        # Basic info group
        basic_group = QGroupBox("Información Básica")
        basic_layout = QFormLayout()
        
        # Provider
        self.provider_combo = QComboBox()
        self.load_providers()
        basic_layout.addRow("Proveedor *:", self.provider_combo)
        
        # Category
        self.category_combo = QComboBox()
        self.category_combo.addItems([cat.value for cat in ExpenseCategoryType])
        basic_layout.addRow("Categoría *:", self.category_combo)
        
        # Concept
        self.concept_input = QLineEdit()
        self.concept_input.setPlaceholderText("Concepto del gasto")
        basic_layout.addRow("Concepto *:", self.concept_input)
        
        # Description
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Descripción detallada")
        self.description_input.setMaximumHeight(80)
        basic_layout.addRow("Descripción:", self.description_input)
        
        # Expense date
        self.expense_date = QDateEdit()
        self.expense_date.setCalendarPopup(True)
        self.expense_date.setDate(QDate.currentDate())
        basic_layout.addRow("Fecha del Gasto *:", self.expense_date)
        
        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)
        
        # Financial info group
        financial_group = QGroupBox("Información Financiera")
        financial_layout = QFormLayout()
        
        # Subtotal
        self.subtotal_input = QDoubleSpinBox()
        self.subtotal_input.setRange(0, 999999.99)
        self.subtotal_input.setDecimals(2)
        self.subtotal_input.setPrefix("S/ ")
        self.subtotal_input.valueChanged.connect(self.calculate_total)
        financial_layout.addRow("Subtotal *:", self.subtotal_input)
        
        # IGV
        igv_layout = QHBoxLayout()
        self.igv_check = QCheckBox("Incluye IGV (18%)")
        self.igv_check.setChecked(True)
        self.igv_check.stateChanged.connect(self.calculate_total)
        igv_layout.addWidget(self.igv_check)
        
        self.igv_amount_label = QLabel("S/ 0.00")
        igv_layout.addWidget(self.igv_amount_label)
        igv_layout.addStretch()
        financial_layout.addRow("IGV:", igv_layout)
        
        # Total
        self.total_label = QLabel("<b>S/ 0.00</b>")
        self.total_label.setStyleSheet("font-size: 14px;")
        financial_layout.addRow("Total:", self.total_label)
        
        financial_group.setLayout(financial_layout)
        layout.addWidget(financial_group)
        
        # Invoice info group
        invoice_group = QGroupBox("Información del Comprobante")
        invoice_layout = QFormLayout()
        
        # Document type
        self.doc_type_combo = QComboBox()
        self.doc_type_combo.addItems(["Factura", "Boleta", "Recibo", "Nota de Venta", "Otro"])
        invoice_layout.addRow("Tipo Documento:", self.doc_type_combo)
        
        # Document number
        self.doc_number_input = QLineEdit()
        self.doc_number_input.setPlaceholderText("Número de documento")
        invoice_layout.addRow("Número:", self.doc_number_input)
        
        # Reference
        self.reference_input = QLineEdit()
        self.reference_input.setPlaceholderText("Referencia o código de operación")
        invoice_layout.addRow("Referencia:", self.reference_input)
        
        invoice_group.setLayout(invoice_layout)
        layout.addWidget(invoice_group)
        
        # Payment info group
        payment_group = QGroupBox("Información del Pago")
        payment_layout = QFormLayout()
        
        # Status
        self.status_combo = QComboBox()
        self.status_combo.addItems([status.value for status in ExpenseStatus])
        self.status_combo.currentTextChanged.connect(self.on_status_changed)
        payment_layout.addRow("Estado:", self.status_combo)
        
        # Payment date
        self.payment_date = QDateEdit()
        self.payment_date.setCalendarPopup(True)
        self.payment_date.setDate(QDate.currentDate())
        self.payment_date.setEnabled(False)
        payment_layout.addRow("Fecha de Pago:", self.payment_date)
        
        # Payment method
        self.payment_method_input = QLineEdit()
        self.payment_method_input.setPlaceholderText("Método de pago")
        self.payment_method_input.setEnabled(False)
        payment_layout.addRow("Método:", self.payment_method_input)
        
        payment_group.setLayout(payment_layout)
        layout.addWidget(payment_group)
        
        # Notes
        notes_layout = QFormLayout()
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Notas adicionales")
        self.notes_input.setMaximumHeight(60)
        notes_layout.addRow("Notas:", self.notes_input)
        layout.addLayout(notes_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_button = QPushButton("Guardar")
        save_button.clicked.connect(self.save_expense)
        
        cancel_button = QPushButton("Cancelar")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
        
        # Calculate initial total
        self.calculate_total()
    
    def load_providers(self):
        """Load providers into combo box"""
        try:
            providers = self.provider_controller.get_all_providers()
            self.provider_combo.clear()
            self.provider_combo.addItem("-- Seleccionar Proveedor --", None)
            
            for provider in providers:
                if provider.is_active:  # Use is_active boolean field
                    display_name = f"{provider.display_name} ({provider.document_number})"
                    self.provider_combo.addItem(display_name, provider.id)
                    
            logger.info(f"Loaded {len([p for p in providers if p.is_active])} active providers")
        except Exception as e:
            logger.error(f"Error loading providers: {e}")
            import traceback
            traceback.print_exc()
    
    def calculate_total(self):
        """Calculate total including IGV"""
        subtotal = self.subtotal_input.value()
        
        if self.igv_check.isChecked():
            igv_amount = subtotal * 0.18
            total = subtotal + igv_amount
        else:
            igv_amount = 0
            total = subtotal
        
        self.igv_amount_label.setText(f"S/ {igv_amount:.2f}")
        self.total_label.setText(f"<b>S/ {total:.2f}</b>")
    
    def on_status_changed(self, status):
        """Handle status change"""
        is_paid = status == ExpenseStatus.PAID.value
        self.payment_date.setEnabled(is_paid)
        self.payment_method_input.setEnabled(is_paid)
    
    def load_expense_data(self):
        """Load expense data into form"""
        # Find and select provider
        if self.expense.provider_id:
            for i in range(self.provider_combo.count()):
                if self.provider_combo.itemData(i) == self.expense.provider_id:
                    self.provider_combo.setCurrentIndex(i)
                    break
        
        # Category - handle both enum and string
        if self.expense.category:
            if hasattr(self.expense.category, 'value'):
                self.category_combo.setCurrentText(self.expense.category.value)
            else:
                self.category_combo.setCurrentText(str(self.expense.category))
        
        # Basic info
        self.concept_input.setText(self.expense.concept)
        if hasattr(self.expense, 'notes') and self.expense.notes:
            self.description_input.setPlainText(self.expense.notes)
        
        self.expense_date.setDate(QDate(
            self.expense.expense_date.year,
            self.expense.expense_date.month,
            self.expense.expense_date.day
        ))
        
        # Financial info
        self.subtotal_input.setValue(self.expense.subtotal)
        self.igv_check.setChecked(self.expense.includes_igv)
        
        # Document info - usar solo campos que existen en el modelo
        if hasattr(self.expense, 'reference') and self.expense.reference:
            self.reference_input.setText(self.expense.reference)
        
        # Payment info
        self.status_combo.setCurrentText(self.expense.status.value)
        
        if self.expense.payment_date:
            self.payment_date.setDate(QDate(
                self.expense.payment_date.year,
                self.expense.payment_date.month,
                self.expense.payment_date.day
            ))
        
        if self.expense.payment_method:
            self.payment_method_input.setText(self.expense.payment_method)
        
        # Notes
        if self.expense.notes:
            self.notes_input.setPlainText(self.expense.notes)
    
    def save_expense(self):
        """Save expense"""
        # Validate required fields
        if self.provider_combo.currentData() is None:
            QMessageBox.warning(self, "Validación", "Debe seleccionar un proveedor")
            return
        
        if not self.concept_input.text().strip():
            QMessageBox.warning(self, "Validación", "El concepto es requerido")
            return
        
        if self.subtotal_input.value() <= 0:
            QMessageBox.warning(self, "Validación", "El subtotal debe ser mayor a 0")
            return
        
        try:
            # Calculate amounts
            subtotal = self.subtotal_input.value()
            includes_igv = self.igv_check.isChecked()
            
            if includes_igv:
                igv_amount = subtotal * 0.18
                total = subtotal + igv_amount
            else:
                igv_amount = 0
                total = subtotal
            
            expense_data = {
                'provider_id': self.provider_combo.currentData(),
                'category': self.category_combo.currentText(),
                'concept': self.concept_input.text().strip(),
                'description': self.description_input.toPlainText().strip() or None,
                'expense_date': self.expense_date.date().toPyDate(),
                'subtotal': subtotal,
                'includes_igv': includes_igv,
                'igv_amount': igv_amount,
                'total': total,
                'document_type': self.doc_type_combo.currentText() or None,
                'document_number': self.doc_number_input.text().strip() or None,
                'reference': self.reference_input.text().strip() or None,
                'status': self.status_combo.currentText(),
                'notes': self.notes_input.toPlainText().strip() or None
            }
            
            # Add payment info if paid
            if expense_data['status'] == ExpenseStatus.PAID.value:
                expense_data['payment_date'] = self.payment_date.date().toPyDate()
                expense_data['payment_method'] = self.payment_method_input.text().strip() or None
            
            if self.expense:
                # Update existing expense
                self.expense_controller.update_expense(self.expense.id, expense_data)
                QMessageBox.information(self, "Éxito", "Gasto actualizado exitosamente")
            else:
                # Create new expense
                self.expense_controller.create_expense(expense_data)
                QMessageBox.information(self, "Éxito", "Gasto creado exitosamente")
            
            self.accept()
            
        except Exception as e:
            logger.error(f"Error saving expense: {e}")
            QMessageBox.critical(self, "Error", f"Error al guardar gasto: {str(e)}")
