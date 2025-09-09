"""
Client Management View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QLabel, QMessageBox, QHeaderView,
    QMenu, QDialog, QFormLayout, QComboBox, QTextEdit, QGroupBox,
    QFileDialog, QCheckBox, QSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QAction, QPixmap
from models.base import SessionLocal
from models.client import Client, DocumentType
from controllers.client_controller import ClientController
import logging
import os

logger = logging.getLogger(__name__)

class ClientView(QWidget):
    """Client management view"""
    
    client_updated = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.controller = ClientController()
        self.setup_ui()
        self.load_clients()
        
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Gestión de Clientes")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar cliente...")
        self.search_input.setMaximumWidth(300)
        self.search_input.textChanged.connect(self.filter_clients)
        header_layout.addWidget(self.search_input)
        
        # Add button
        add_button = QPushButton("➕ Nuevo Cliente")
        add_button.clicked.connect(self.show_add_dialog)
        header_layout.addWidget(add_button)
        
        layout.addLayout(header_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "ID", "Tipo Doc", "Nro. Documento", "Razón Social", 
            "Nombre Comercial", "Teléfono", "Email", "Dirección", "Estado"
        ])
        
        # Configure table
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        
        # Hide ID column
        self.table.setColumnHidden(0, True)
        
        # Set column widths
        self.table.setColumnWidth(1, 80)  # Tipo Doc
        self.table.setColumnWidth(2, 120)  # Nro. Documento
        self.table.setColumnWidth(3, 200)  # Razón Social
        self.table.setColumnWidth(4, 180)  # Nombre Comercial
        self.table.setColumnWidth(5, 100)  # Teléfono
        self.table.setColumnWidth(6, 150)  # Email
        self.table.setColumnWidth(7, 200)  # Dirección
        self.table.setColumnWidth(8, 80)   # Estado
        
        # Context menu
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        
        # Double click to edit
        self.table.itemDoubleClicked.connect(self.edit_client)
        
        layout.addWidget(self.table)
        
        # Summary
        self.summary_label = QLabel()
        layout.addWidget(self.summary_label)
        
        self.setLayout(layout)
        
    def load_clients(self):
        """Load clients from database"""
        try:
            clients = self.controller.get_all_clients()
            self.populate_table(clients)
            self.update_summary(len(clients))
        except Exception as e:
            logger.error(f"Error loading clients: {e}")
            QMessageBox.critical(self, "Error", f"Error al cargar clientes: {str(e)}")
            
    def populate_table(self, clients):
        """Populate table with clients"""
        self.table.setRowCount(len(clients))
        
        for row, client in enumerate(clients):
            # ID
            self.table.setItem(row, 0, QTableWidgetItem(str(client.id)))
            
            # Document Type
            self.table.setItem(row, 1, QTableWidgetItem(client.document_type.value))
            
            # Document Number
            self.table.setItem(row, 2, QTableWidgetItem(client.document_number))
            
            # Business Name
            self.table.setItem(row, 3, QTableWidgetItem(client.business_name))
            
            # Commercial Name
            self.table.setItem(row, 4, QTableWidgetItem(client.commercial_name or ""))
            
            # Phone
            self.table.setItem(row, 5, QTableWidgetItem(client.phone or ""))
            
            # Email
            self.table.setItem(row, 6, QTableWidgetItem(client.email or ""))
            
            # Address
            self.table.setItem(row, 7, QTableWidgetItem(client.address or ""))
            
            # Status
            status_item = QTableWidgetItem("Activo" if client.is_active else "Inactivo")
            if client.is_active:
                status_item.setForeground(Qt.GlobalColor.green)
            else:
                status_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(row, 8, status_item)
            
    def update_summary(self, total):
        """Update summary label"""
        active = sum(1 for row in range(self.table.rowCount()) 
                    if self.table.item(row, 8).text() == "Activo")
        self.summary_label.setText(
            f"Total: {total} clientes | Activos: {active} | Inactivos: {total - active}"
        )
        
    def filter_clients(self):
        """Filter clients based on search input"""
        search_text = self.search_input.text().lower()
        
        for row in range(self.table.rowCount()):
            match = False
            for col in range(1, self.table.columnCount()):  # Skip ID column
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
        
        # Get selected client
        row = self.table.currentRow()
        client_id = int(self.table.item(row, 0).text())
        client = self.controller.get_client_by_id(client_id)
        
        # Actions
        edit_action = QAction("✏️ Editar", self)
        edit_action.triggered.connect(lambda: self.edit_client())
        menu.addAction(edit_action)
        
        menu.addSeparator()
        
        # View subscriptions (only if has subscriptions)
        if client and client.subscriptions:
            view_subs_action = QAction("📋 Ver Suscripciones", self)
            view_subs_action.triggered.connect(lambda: self.view_subscriptions(client))
            menu.addAction(view_subs_action)
        
        # Payment history
        payment_history_action = QAction("💰 Historial de Pagos", self)
        payment_history_action.triggered.connect(lambda: self.view_payment_history(client))
        menu.addAction(payment_history_action)
        
        # Subscription history
        subscription_history_action = QAction("📋 Historial de Suscripciones", self)
        subscription_history_action.triggered.connect(lambda: self.view_subscription_history(client))
        menu.addAction(subscription_history_action)
        
        menu.addSeparator()
        
        delete_action = QAction("🗑️ Eliminar", self)
        delete_action.triggered.connect(lambda: self.delete_client(client))
        menu.addAction(delete_action)
        
        menu.exec(self.table.mapToGlobal(position))
        
    def show_add_dialog(self):
        """Show add client dialog"""
        dialog = ClientDialog(self)
        if dialog.exec():
            client_data = dialog.get_data()
            try:
                self.controller.create_client(client_data)
                self.load_clients()
                QMessageBox.information(self, "Éxito", "Cliente creado exitosamente")
            except Exception as e:
                logger.error(f"Error creating client: {e}")
                QMessageBox.critical(self, "Error", f"Error al crear cliente: {str(e)}")
                
    def edit_client(self):
        """Edit selected client"""
        if not self.table.selectedItems():
            return
            
        row = self.table.currentRow()
        client_id = int(self.table.item(row, 0).text())
        client = self.controller.get_client_by_id(client_id)
        
        if client:
            dialog = ClientDialog(self, client)
            if dialog.exec():
                client_data = dialog.get_data()
                try:
                    self.controller.update_client(client_id, client_data)
                    self.load_clients()
                    QMessageBox.information(self, "Éxito", "Cliente actualizado exitosamente")
                except Exception as e:
                    logger.error(f"Error updating client: {e}")
                    QMessageBox.critical(self, "Error", f"Error al actualizar cliente: {str(e)}")
                    
    def delete_client(self, client):
        """Delete client"""
        reply = QMessageBox.question(
            self,
            "Confirmar Eliminación",
            f"¿Está seguro de eliminar el cliente {client.business_name}?\n"
            f"Se eliminarán también todas sus suscripciones y pagos asociados.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.controller.delete_client(client.id)
                self.load_clients()
                QMessageBox.information(self, "Éxito", "Cliente eliminado exitosamente")
            except Exception as e:
                logger.error(f"Error deleting client: {e}")
                QMessageBox.critical(self, "Error", f"Error al eliminar cliente: {str(e)}")
                
    def toggle_client_status(self, client):
        """Toggle client active status"""
        try:
            self.controller.toggle_client_status(client.id)
            self.load_clients()
            status = "desactivado" if client.is_active else "activado"
            QMessageBox.information(self, "Éxito", f"Cliente {status} exitosamente")
        except Exception as e:
            logger.error(f"Error toggling client status: {e}")
            QMessageBox.critical(self, "Error", f"Error al cambiar estado: {str(e)}")
            
    def view_subscriptions(self, client):
        """View client subscriptions"""
        QMessageBox.information(self, "Suscripciones", 
            f"Ver suscripciones de {client.business_name} - En desarrollo")
    
    def view_payment_history(self, client):
        """View detailed payment history"""
        from .payment_history_dialog import PaymentHistoryDialog
        dialog = PaymentHistoryDialog(client.id, parent=self)
        dialog.exec()
    
    def view_subscription_history(self, client):
        """View detailed subscription history"""
        from .subscription_history_dialog import SubscriptionHistoryDialog
        dialog = SubscriptionHistoryDialog(client.id, parent=self)
        dialog.exec()
        
    def refresh(self):
        """Refresh the view"""
        self.load_clients()


class ClientDialog(QDialog):
    """Dialog for adding/editing clients"""
    
    def __init__(self, parent=None, client=None):
        super().__init__(parent)
        self.client = client
        self.logo_path = None
        self.setup_ui()
        if client:
            self.load_client_data()
            
    def setup_ui(self):
        """Setup dialog UI"""
        self.setWindowTitle("Agregar Cliente" if not self.client else "Editar Cliente")
        self.setMinimumWidth(600)
        
        layout = QVBoxLayout()
        
        # Form
        form_layout = QFormLayout()
        
        # Document info group
        doc_group = QGroupBox("Información del Documento")
        doc_layout = QFormLayout()
        
        self.doc_type_combo = QComboBox()
        for doc_type in DocumentType:
            self.doc_type_combo.addItem(doc_type.value, doc_type)
        doc_layout.addRow("Tipo de Documento:", self.doc_type_combo)
        
        self.doc_number_input = QLineEdit()
        self.doc_number_input.setPlaceholderText("Ingrese número de documento")
        doc_layout.addRow("Número:", self.doc_number_input)
        
        doc_group.setLayout(doc_layout)
        layout.addWidget(doc_group)
        
        # Business info group
        business_group = QGroupBox("Información Empresarial")
        business_layout = QFormLayout()
        
        self.business_name_input = QLineEdit()
        self.business_name_input.setPlaceholderText("Razón social de la empresa")
        business_layout.addRow("Razón Social: *", self.business_name_input)
        
        self.commercial_name_input = QLineEdit()
        self.commercial_name_input.setPlaceholderText("Nombre comercial (opcional)")
        business_layout.addRow("Nombre Comercial:", self.commercial_name_input)
        
        self.legal_rep_input = QLineEdit()
        self.legal_rep_input.setPlaceholderText("Representante legal (opcional)")
        business_layout.addRow("Representante Legal:", self.legal_rep_input)
        
        business_group.setLayout(business_layout)
        layout.addWidget(business_group)
        
        # Contact info group
        contact_group = QGroupBox("Información de Contacto")
        contact_layout = QFormLayout()
        
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Número de teléfono")
        contact_layout.addRow("Teléfono:", self.phone_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("correo@ejemplo.com")
        contact_layout.addRow("Email:", self.email_input)
        
        self.address_input = QTextEdit()
        self.address_input.setPlaceholderText("Dirección completa")
        self.address_input.setMaximumHeight(60)
        contact_layout.addRow("Dirección:", self.address_input)
        
        self.details_input = QTextEdit()
        self.details_input.setPlaceholderText("Detalles adicionales (opcional)")
        self.details_input.setMaximumHeight(60)
        contact_layout.addRow("Detalles Adicionales:", self.details_input)
        
        contact_group.setLayout(contact_layout)
        layout.addWidget(contact_group)
        
        # Logo section
        logo_layout = QHBoxLayout()
        logo_layout.addWidget(QLabel("Logo:"))
        
        self.logo_label = QLabel("Sin logo")
        self.logo_label.setMaximumHeight(50)
        logo_layout.addWidget(self.logo_label)
        
        self.logo_button = QPushButton("Seleccionar Logo")
        self.logo_button.clicked.connect(self.select_logo)
        logo_layout.addWidget(self.logo_button)
        
        logo_layout.addStretch()
        layout.addLayout(logo_layout)
        
        # Active checkbox
        self.active_check = QCheckBox("Cliente Activo")
        self.active_check.setChecked(True)
        layout.addWidget(self.active_check)
        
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
        
    def select_logo(self):
        """Select logo image"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar Logo",
            "",
            "Imágenes (*.png *.jpg *.jpeg *.gif *.bmp)"
        )
        
        if file_path:
            self.logo_path = file_path
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio)
                self.logo_label.setPixmap(pixmap)
            
    def load_client_data(self):
        """Load client data into form"""
        self.doc_type_combo.setCurrentText(self.client.document_type.value)
        self.doc_number_input.setText(self.client.document_number)
        self.business_name_input.setText(self.client.business_name)
        self.commercial_name_input.setText(self.client.commercial_name or "")
        self.legal_rep_input.setText(self.client.legal_representative or "")
        self.phone_input.setText(self.client.phone or "")
        self.email_input.setText(self.client.email or "")
        self.address_input.setPlainText(self.client.address or "")
        self.details_input.setPlainText(self.client.additional_details or "")
        self.active_check.setChecked(self.client.is_active)
        
        if self.client.logo_path and os.path.exists(self.client.logo_path):
            pixmap = QPixmap(self.client.logo_path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio)
                self.logo_label.setPixmap(pixmap)
                self.logo_path = self.client.logo_path
                
    def get_data(self):
        """Get form data"""
        return {
            'document_type': self.doc_type_combo.currentData(),
            'document_number': self.doc_number_input.text().strip(),
            'business_name': self.business_name_input.text().strip(),
            'commercial_name': self.commercial_name_input.text().strip() or None,
            'legal_representative': self.legal_rep_input.text().strip() or None,
            'phone': self.phone_input.text().strip() or None,
            'email': self.email_input.text().strip() or None,
            'address': self.address_input.toPlainText().strip() or None,
            'additional_details': self.details_input.toPlainText().strip() or None,
            'logo_path': self.logo_path,
            'is_active': self.active_check.isChecked()
        }
