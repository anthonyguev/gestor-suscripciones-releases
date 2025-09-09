"""
Provider Management View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QLabel, QMessageBox, QHeaderView,
    QMenu, QTabWidget
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction
from models.base import SessionLocal
from models.provider import Provider
from controllers.provider_controller import ProviderController
from config.settings import DEFAULT_CURRENCY
import logging

logger = logging.getLogger(__name__)

class ProviderView(QWidget):
    """Provider management view"""
    
    refresh_signal = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.controller = ProviderController()
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        # Title
        title = QLabel("🏢 Gestión de Proveedores")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Search
        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar proveedor...")
        self.search_input.setMaximumWidth(300)
        self.search_input.textChanged.connect(self.filter_providers)
        header_layout.addWidget(self.search_input)
        
        # Add button
        add_button = QPushButton("➕ Nuevo Proveedor")
        add_button.clicked.connect(self.add_provider)
        header_layout.addWidget(add_button)
        
        layout.addLayout(header_layout)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # Providers tab
        providers_widget = QWidget()
        providers_layout = QVBoxLayout()
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Nombre", "RUC", "Tipo", "Contacto", 
            "Email", "Teléfono", "Estado"
        ])
        
        # Configure table
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.setColumnHidden(0, True)  # Hide ID
        
        # Context menu
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        
        providers_layout.addWidget(self.table)
        providers_widget.setLayout(providers_layout)
        
        self.tabs.addTab(providers_widget, "Proveedores")
        
        # Expenses tab (placeholder)
        expenses_widget = QWidget()
        expenses_layout = QVBoxLayout()
        expenses_label = QLabel("Gestión de gastos - Próximamente")
        expenses_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        expenses_layout.addWidget(expenses_label)
        expenses_widget.setLayout(expenses_layout)
        
        self.tabs.addTab(expenses_widget, "Gastos")
        
        layout.addWidget(self.tabs)
        
        # Summary
        self.summary_label = QLabel("Total: 0 proveedores")
        layout.addWidget(self.summary_label)
        
        self.setLayout(layout)
        
    def load_data(self):
        """Load providers data"""
        try:
            db = SessionLocal()
            providers = db.query(Provider).all()
            self.populate_table(providers)
            self.summary_label.setText(f"Total: {len(providers)} proveedores")
            db.close()
        except Exception as e:
            logger.error(f"Error loading providers: {e}")
            
    def populate_table(self, providers):
        """Populate table with providers"""
        self.table.setRowCount(len(providers))
        
        for row, provider in enumerate(providers):
            self.table.setItem(row, 0, QTableWidgetItem(str(provider.id)))
            self.table.setItem(row, 1, QTableWidgetItem(provider.business_name))
            self.table.setItem(row, 2, QTableWidgetItem(provider.document_number or "-"))
            self.table.setItem(row, 3, QTableWidgetItem("-"))  # Category not implemented yet
            self.table.setItem(row, 4, QTableWidgetItem("-"))  # Contact name not in model
            self.table.setItem(row, 5, QTableWidgetItem(provider.email or "-"))
            self.table.setItem(row, 6, QTableWidgetItem(provider.phone or "-"))
            
            status_item = QTableWidgetItem("Activo" if provider.is_active else "Inactivo")
            if provider.is_active:
                status_item.setForeground(Qt.GlobalColor.green)
            else:
                status_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(row, 7, status_item)
            
    def filter_providers(self):
        """Filter providers based on search"""
        search_text = self.search_input.text().lower()
        
        for row in range(self.table.rowCount()):
            match = False
            for col in range(1, self.table.columnCount()):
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
        
        edit_action = QAction("✏️ Editar", self)
        edit_action.triggered.connect(self.edit_provider)
        menu.addAction(edit_action)
        
        menu.addSeparator()
        
        delete_action = QAction("🗑️ Eliminar", self)
        delete_action.triggered.connect(self.delete_provider)
        menu.addAction(delete_action)
        
        menu.exec(self.table.mapToGlobal(position))
        
    def add_provider(self):
        """Add new provider"""
        from .provider_dialog import ProviderDialog
        dialog = ProviderDialog(parent=self)
        if dialog.exec():
            self.load_data()
            self.refresh_signal.emit()
        
    def edit_provider(self):
        """Edit selected provider"""
        row = self.table.currentRow()
        if row < 0:
            return
        
        provider_id = int(self.table.item(row, 0).text())
        provider = self.controller.get_provider_by_id(provider_id)
        
        if provider:
            from .provider_dialog import ProviderDialog
            dialog = ProviderDialog(provider=provider, parent=self)
            if dialog.exec():
                self.load_data()
                self.refresh_signal.emit()
        
    def delete_provider(self):
        """Delete selected provider"""
        row = self.table.currentRow()
        if row < 0:
            return
        
        provider_id = int(self.table.item(row, 0).text())
        provider_name = self.table.item(row, 1).text()
        
        reply = QMessageBox.question(self, "Eliminar Proveedor",
            f"¿Está seguro de eliminar el proveedor '{provider_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.controller.delete_provider(provider_id)
                self.load_data()
                self.refresh_signal.emit()
                QMessageBox.information(self, "Éxito", "Proveedor eliminado exitosamente")
            except Exception as e:
                logger.error(f"Error deleting provider: {e}")
                QMessageBox.critical(self, "Error", f"Error al eliminar proveedor: {str(e)}")
        
    def refresh(self):
        """Refresh the view"""
        self.load_data()
