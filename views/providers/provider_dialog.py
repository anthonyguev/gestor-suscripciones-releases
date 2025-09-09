"""
Provider Dialog for adding/editing providers
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QComboBox, QTextEdit, QCheckBox, QMessageBox,
    QGroupBox
)
from PyQt6.QtCore import Qt
from models.base import SessionLocal
from models.provider import Provider, ProviderStatus
from controllers.provider_controller import ProviderController
import logging

logger = logging.getLogger(__name__)

class ProviderDialog(QDialog):
    """Dialog for adding/editing providers"""
    
    def __init__(self, provider=None, parent=None):
        super().__init__(parent)
        self.provider = provider
        self.controller = ProviderController()
        self.setup_ui()
        
        if self.provider:
            self.load_provider_data()
    
    def setup_ui(self):
        """Setup the UI"""
        self.setWindowTitle("Nuevo Proveedor" if not self.provider else "Editar Proveedor")
        self.setModal(True)
        self.resize(500, 600)
        
        layout = QVBoxLayout()
        
        # Basic info group
        basic_group = QGroupBox("Información Básica")
        basic_layout = QFormLayout()
        
        # Name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Nombre del proveedor")
        basic_layout.addRow("Nombre *:", self.name_input)
        
        # Document type and number
        doc_layout = QHBoxLayout()
        self.doc_type_combo = QComboBox()
        self.doc_type_combo.addItems(["RUC", "DNI", "CE", "PASSPORT", "Otro"])
        doc_layout.addWidget(self.doc_type_combo)
        
        self.doc_number_input = QLineEdit()
        self.doc_number_input.setPlaceholderText("Número de documento")
        doc_layout.addWidget(self.doc_number_input)
        
        basic_layout.addRow("Documento *:", doc_layout)
        
        # Category (simplified for now)
        self.category_combo = QComboBox()
        self.category_combo.addItems(["Servicios", "Productos", "Software", "Hardware", "Consultoría", "Otros"])
        basic_layout.addRow("Categoría:", self.category_combo)
        
        # Description
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Descripción del proveedor")
        self.description_input.setMaximumHeight(80)
        basic_layout.addRow("Descripción:", self.description_input)
        
        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)
        
        # Contact info group
        contact_group = QGroupBox("Información de Contacto")
        contact_layout = QFormLayout()
        
        # Contact name
        self.contact_name_input = QLineEdit()
        self.contact_name_input.setPlaceholderText("Nombre del contacto")
        contact_layout.addRow("Contacto:", self.contact_name_input)
        
        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("correo@ejemplo.com")
        contact_layout.addRow("Email:", self.email_input)
        
        # Phone
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Número de teléfono")
        contact_layout.addRow("Teléfono:", self.phone_input)
        
        # Address
        self.address_input = QTextEdit()
        self.address_input.setPlaceholderText("Dirección completa")
        self.address_input.setMaximumHeight(60)
        contact_layout.addRow("Dirección:", self.address_input)
        
        # Website
        self.website_input = QLineEdit()
        self.website_input.setPlaceholderText("https://www.ejemplo.com")
        contact_layout.addRow("Sitio Web:", self.website_input)
        
        contact_group.setLayout(contact_layout)
        layout.addWidget(contact_group)
        
        # Banking info group
        banking_group = QGroupBox("Información Bancaria")
        banking_layout = QFormLayout()
        
        # Bank name
        self.bank_name_input = QLineEdit()
        self.bank_name_input.setPlaceholderText("Nombre del banco")
        banking_layout.addRow("Banco:", self.bank_name_input)
        
        # Account number
        self.account_number_input = QLineEdit()
        self.account_number_input.setPlaceholderText("Número de cuenta")
        banking_layout.addRow("Cuenta:", self.account_number_input)
        
        # CCI
        self.cci_input = QLineEdit()
        self.cci_input.setPlaceholderText("Código CCI")
        banking_layout.addRow("CCI:", self.cci_input)
        
        banking_group.setLayout(banking_layout)
        layout.addWidget(banking_group)
        
        # Status
        self.active_check = QCheckBox("Proveedor Activo")
        self.active_check.setChecked(True)
        layout.addWidget(self.active_check)
        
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
        save_button.clicked.connect(self.save_provider)
        
        cancel_button = QPushButton("Cancelar")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_provider_data(self):
        """Load provider data into form"""
        self.name_input.setText(self.provider.business_name)
        
        if self.provider.document_type:
            doc_type_map = {
                'RUC': 'RUC',
                'DNI': 'DNI', 
                'CE': 'CE',
                'OTHER': 'Otro'
            }
            self.doc_type_combo.setCurrentText(doc_type_map.get(self.provider.document_type.value, 'Otro'))
        if self.provider.document_number:
            self.doc_number_input.setText(self.provider.document_number)
        
        if self.provider.additional_details:
            self.description_input.setPlainText(self.provider.additional_details)
        
        if self.provider.email:
            self.email_input.setText(self.provider.email)
        if self.provider.phone:
            self.phone_input.setText(self.provider.phone)
        if self.provider.address:
            self.address_input.setPlainText(self.provider.address)
        
        self.active_check.setChecked(self.provider.is_active)
        
        # These fields don't exist in the model yet but are in the form
        # We'll leave them empty for now
    
    def save_provider(self):
        """Save provider"""
        # Validate required fields
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Validación", "El nombre es requerido")
            return
        
        if not self.doc_number_input.text().strip():
            QMessageBox.warning(self, "Validación", "El número de documento es requerido")
            return
        
        try:
            # Map document type correctly
            from models.client import DocumentType
            doc_type_map = {
                'RUC': DocumentType.RUC,
                'DNI': DocumentType.DNI,
                'CE': DocumentType.CE,
                'PASSPORT': DocumentType.PASSPORT,
                'Otro': DocumentType.OTHER
            }
            
            provider_data = {
                'business_name': self.name_input.text().strip(),
                'document_type': doc_type_map.get(self.doc_type_combo.currentText(), DocumentType.DNI),
                'document_number': self.doc_number_input.text().strip(),
                'commercial_name': self.name_input.text().strip(),  # Use same as business name
                'additional_details': self.description_input.toPlainText().strip() or None,
                'email': self.email_input.text().strip() or None,
                'phone': self.phone_input.text().strip() or None,
                'address': self.address_input.toPlainText().strip() or None,
                'is_active': self.active_check.isChecked()
            }
            
            if self.provider:
                # Update existing provider
                self.controller.update_provider(self.provider.id, provider_data)
                QMessageBox.information(self, "Éxito", "Proveedor actualizado exitosamente")
            else:
                # Create new provider
                self.controller.create_provider(provider_data)
                QMessageBox.information(self, "Éxito", "Proveedor creado exitosamente")
            
            self.accept()
            
        except Exception as e:
            logger.error(f"Error saving provider: {e}")
            QMessageBox.critical(self, "Error", f"Error al guardar proveedor: {str(e)}")
