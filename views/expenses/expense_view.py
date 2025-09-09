"""
Expense Management View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QLabel, QMessageBox, QDateEdit,
    QMenu, QComboBox, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QAction
from models.base import SessionLocal
from models.expense import Expense
from controllers.expense_controller import ExpenseController
from controllers.provider_controller import ProviderController
from controllers.payment_controller import PaymentController
import logging

logger = logging.getLogger(__name__)

class ExpenseView(QWidget):
    """Expense management view"""
    
    refresh_signal = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.expense_controller = ExpenseController()
        self.provider_controller = ProviderController()
        self.payment_controller = PaymentController()
        self.setup_ui()
        self.load_expenses()
    
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        # Title
        title = QLabel("💰 Gestión de Gastos")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Filters
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Todos", "Pendientes", "Pagados", "Cancelados"])
        header_layout.addWidget(QLabel("Filtrar:"))
        header_layout.addWidget(self.filter_combo)
        # Date filter
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addMonths(-1))
        header_layout.addWidget(QLabel("Desde:"))
        header_layout.addWidget(self.date_from)
        
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        header_layout.addWidget(QLabel("Hasta:"))
        header_layout.addWidget(self.date_to)
        
        # Add button
        add_button = QPushButton("➕ Nuevo Gasto")
        add_button.clicked.connect(self.add_expense)
        header_layout.addWidget(add_button)
        
        layout.addLayout(header_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Fecha", "Proveedor", "Concepto", "Subtotal", "IGV", "Total", "Estado"
        ])
        
        # Configure table
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.setColumnHidden(0, True)
        
        # Context menu
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        
        layout.addWidget(self.table)
        
        # Summary
        self.summary_label = QLabel()
        layout.addWidget(self.summary_label)
        
        self.setLayout(layout)
    
    def load_expenses(self):
        """Load expenses from database"""
        try:
            expenses = self.expense_controller.get_all_expenses()
            self.populate_table(expenses)
            self.update_summary(expenses)
        except Exception as e:
            logger.error(f"Error loading expenses: {e}")
    
    def populate_table(self, expenses):
        """Populate table with expenses"""
        self.table.setRowCount(len(expenses))
        
        for row, expense in enumerate(expenses):
            self.table.setItem(row, 0, QTableWidgetItem(str(expense.id)))
            self.table.setItem(row, 1, QTableWidgetItem(expense.expense_date.strftime("%d/%m/%Y")))
            self.table.setItem(row, 2, QTableWidgetItem(expense.provider.display_name if expense.provider else "-"))
            self.table.setItem(row, 3, QTableWidgetItem(expense.concept))
            self.table.setItem(row, 4, QTableWidgetItem(f"S/ {expense.subtotal:.2f}"))
            self.table.setItem(row, 5, QTableWidgetItem(f"S/ {expense.igv_amount:.2f}"))
            self.table.setItem(row, 6, QTableWidgetItem(f"S/ {expense.total:.2f}"))
            self.table.setItem(row, 7, QTableWidgetItem(expense.status.value))
    
    def update_summary(self, expenses):
        """Update summary label"""
        total = sum(e.total for e in expenses)
        self.summary_label.setText(f"Total: {len(expenses)} gastos | Total: S/ {total:.2f}")
    
    def show_context_menu(self, position):
        """Show context menu"""
        if self.table.currentRow() < 0:
            return
        
        menu = QMenu()
        
        edit_action = QAction("✏️ Editar", self)
        edit_action.triggered.connect(self.edit_expense)
        menu.addAction(edit_action)
        
        delete_action = QAction("🗑️ Eliminar", self)
        delete_action.triggered.connect(self.delete_expense)
        menu.addAction(delete_action)
        
        menu.exec(self.table.mapToGlobal(position))
    
    def add_expense(self):
        """Add new expense"""
        from .expense_dialog import ExpenseDialog
        dialog = ExpenseDialog(parent=self)
        if dialog.exec():
            self.load_expenses()
            self.refresh_signal.emit()
    
    def edit_expense(self):
        """Edit selected expense"""
        row = self.table.currentRow()
        if row < 0:
            return
        
        expense_id = int(self.table.item(row, 0).text())
        expense = self.expense_controller.get_expense_by_id(expense_id)
        
        if expense:
            from .expense_dialog import ExpenseDialog
            dialog = ExpenseDialog(expense=expense, parent=self)
            if dialog.exec():
                self.load_expenses()
                self.refresh_signal.emit()
    
    def delete_expense(self):
        """Delete selected expense"""
        row = self.table.currentRow()
        if row < 0:
            return
        
        reply = QMessageBox.question(self, "Eliminar Gasto",
            "¿Está seguro de eliminar este gasto?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                expense_id = int(self.table.item(row, 0).text())
                self.expense_controller.delete_expense(expense_id)
                self.load_expenses()
                QMessageBox.information(self, "Éxito", "Gasto eliminado exitosamente")
            except Exception as e:
                logger.error(f"Error deleting expense: {e}")
                QMessageBox.critical(self, "Error", f"Error al eliminar gasto: {str(e)}")
    
    def refresh(self):
        """Refresh the view"""
        self.load_expenses()
