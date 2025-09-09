"""
Plan Management View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QLabel, QMessageBox, QHeaderView,
    QMenu, QDialog, QFormLayout, QComboBox, QTextEdit, QGroupBox,
    QDoubleSpinBox, QCheckBox, QSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction
from models.base import SessionLocal
from models.plan import Plan, DurationUnit
from controllers.plan_controller import PlanController
from config.settings import DEFAULT_IGV, DEFAULT_CURRENCY
import logging

logger = logging.getLogger(__name__)

class PlanView(QWidget):
    """Plan management view"""
    
    plan_updated = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.controller = PlanController()
        self.setup_ui()
        self.load_plans()
        
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Gestión de Planes")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar plan...")
        self.search_input.setMaximumWidth(300)
        self.search_input.textChanged.connect(self.filter_plans)
        header_layout.addWidget(self.search_input)
        
        # Add button
        add_button = QPushButton("➕ Nuevo Plan")
        add_button.clicked.connect(self.show_add_dialog)
        header_layout.addWidget(add_button)
        
        layout.addLayout(header_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Nombre", "Descripción", "Subtotal", "IGV", 
            "Total", "Duración", "Estado"
        ])
        
        # Configure table
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        
        # Hide ID column
        self.table.setColumnHidden(0, True)
        
        # Set column widths
        self.table.setColumnWidth(1, 200)  # Nombre
        self.table.setColumnWidth(2, 250)  # Descripción
        self.table.setColumnWidth(3, 100)  # Subtotal
        self.table.setColumnWidth(4, 80)   # IGV
        self.table.setColumnWidth(5, 100)  # Total
        self.table.setColumnWidth(6, 120)  # Duración
        self.table.setColumnWidth(7, 80)   # Estado
        
        # Context menu
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        
        # Double click to edit
        self.table.itemDoubleClicked.connect(self.edit_plan)
        
        layout.addWidget(self.table)
        
        # Summary
        self.summary_label = QLabel()
        layout.addWidget(self.summary_label)
        
        self.setLayout(layout)
        
    def load_plans(self):
        """Load plans from database"""
        try:
            plans = self.controller.get_all_plans()
            self.populate_table(plans)
            self.update_summary(len(plans))
        except Exception as e:
            logger.error(f"Error loading plans: {e}")
            QMessageBox.critical(self, "Error", f"Error al cargar planes: {str(e)}")
            
    def populate_table(self, plans):
        """Populate table with plans"""
        self.table.setRowCount(len(plans))
        
        for row, plan in enumerate(plans):
            # ID
            self.table.setItem(row, 0, QTableWidgetItem(str(plan.id)))
            
            # Name
            self.table.setItem(row, 1, QTableWidgetItem(plan.name))
            
            # Description
            self.table.setItem(row, 2, QTableWidgetItem(plan.description or ""))
            
            # Subtotal
            subtotal_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {plan.subtotal:.2f}")
            subtotal_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row, 3, subtotal_item)
            
            # IGV
            igv_text = "Incluido" if plan.includes_igv else f"{plan.igv_percentage}%"
            self.table.setItem(row, 4, QTableWidgetItem(igv_text))
            
            # Total
            total_item = QTableWidgetItem(f"{DEFAULT_CURRENCY} {plan.total:.2f}")
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.table.setItem(row, 5, total_item)
            
            # Duration
            duration_text = f"{plan.duration_quantity} {self._get_duration_text(plan.duration_unit, plan.duration_quantity)}"
            self.table.setItem(row, 6, QTableWidgetItem(duration_text))
            
            # Status
            status_item = QTableWidgetItem("Activo" if plan.is_active else "Inactivo")
            if plan.is_active:
                status_item.setForeground(Qt.GlobalColor.green)
            else:
                status_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(row, 7, status_item)
            
    def _get_duration_text(self, unit, quantity):
        """Get duration text in Spanish"""
        if unit == DurationUnit.DAYS:
            return "día" if quantity == 1 else "días"
        elif unit == DurationUnit.WEEKS:
            return "semana" if quantity == 1 else "semanas"
        elif unit == DurationUnit.MONTHS:
            return "mes" if quantity == 1 else "meses"
        elif unit == DurationUnit.YEARS:
            return "año" if quantity == 1 else "años"
            
    def update_summary(self, total):
        """Update summary label"""
        active = sum(1 for row in range(self.table.rowCount()) 
                    if self.table.item(row, 7).text() == "Activo")
        self.summary_label.setText(
            f"Total: {total} planes | Activos: {active} | Inactivos: {total - active}"
        )
        
    def filter_plans(self):
        """Filter plans based on search input"""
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
        
        # Get selected plan
        row = self.table.currentRow()
        plan_id = int(self.table.item(row, 0).text())
        plan = self.controller.get_plan_by_id(plan_id)
        
        # Actions
        edit_action = QAction("✏️ Editar", self)
        edit_action.triggered.connect(lambda: self.edit_plan())
        menu.addAction(edit_action)
        
        duplicate_action = QAction("📋 Duplicar", self)
        duplicate_action.triggered.connect(lambda: self.duplicate_plan(plan))
        menu.addAction(duplicate_action)
        
        menu.addSeparator()
        
        # Toggle status
        if plan and plan.is_active:
            deactivate_action = QAction("🚫 Desactivar", self)
            deactivate_action.triggered.connect(lambda: self.toggle_plan_status(plan))
            menu.addAction(deactivate_action)
        else:
            activate_action = QAction("✅ Activar", self)
            activate_action.triggered.connect(lambda: self.toggle_plan_status(plan))
            menu.addAction(activate_action)
        
        menu.addSeparator()
        
        delete_action = QAction("🗑️ Eliminar", self)
        delete_action.triggered.connect(lambda: self.delete_plan(plan))
        menu.addAction(delete_action)
        
        menu.exec(self.table.mapToGlobal(position))
        
    def show_add_dialog(self):
        """Show add plan dialog"""
        dialog = PlanDialog(self)
        if dialog.exec():
            plan_data = dialog.get_data()
            try:
                self.controller.create_plan(plan_data)
                self.load_plans()
                QMessageBox.information(self, "Éxito", "Plan creado exitosamente")
            except Exception as e:
                logger.error(f"Error creating plan: {e}")
                QMessageBox.critical(self, "Error", f"Error al crear plan: {str(e)}")
                
    def edit_plan(self):
        """Edit selected plan"""
        if not self.table.selectedItems():
            return
            
        row = self.table.currentRow()
        plan_id = int(self.table.item(row, 0).text())
        plan = self.controller.get_plan_by_id(plan_id)
        
        if plan:
            dialog = PlanDialog(self, plan)
            if dialog.exec():
                plan_data = dialog.get_data()
                try:
                    self.controller.update_plan(plan_id, plan_data)
                    self.load_plans()
                    QMessageBox.information(self, "Éxito", "Plan actualizado exitosamente")
                except Exception as e:
                    logger.error(f"Error updating plan: {e}")
                    QMessageBox.critical(self, "Error", f"Error al actualizar plan: {str(e)}")
                    
    def duplicate_plan(self, plan):
        """Duplicate a plan"""
        try:
            plan_data = {
                'name': f"{plan.name} (Copia)",
                'description': plan.description,
                'subtotal': plan.subtotal,
                'includes_igv': plan.includes_igv,
                'igv_percentage': plan.igv_percentage,
                'duration_quantity': plan.duration_quantity,
                'duration_unit': plan.duration_unit,
                'is_active': True
            }
            self.controller.create_plan(plan_data)
            self.load_plans()
            QMessageBox.information(self, "Éxito", "Plan duplicado exitosamente")
        except Exception as e:
            logger.error(f"Error duplicating plan: {e}")
            QMessageBox.critical(self, "Error", f"Error al duplicar plan: {str(e)}")
            
    def delete_plan(self, plan):
        """Delete plan"""
        reply = QMessageBox.question(
            self,
            "Confirmar Eliminación",
            f"¿Está seguro de eliminar el plan {plan.name}?\n"
            f"No se puede eliminar si tiene suscripciones asociadas.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.controller.delete_plan(plan.id)
                self.load_plans()
                QMessageBox.information(self, "Éxito", "Plan eliminado exitosamente")
            except Exception as e:
                logger.error(f"Error deleting plan: {e}")
                QMessageBox.critical(self, "Error", f"Error al eliminar plan: {str(e)}")
                
    def toggle_plan_status(self, plan):
        """Toggle plan active status"""
        try:
            self.controller.toggle_plan_status(plan.id)
            self.load_plans()
            status = "desactivado" if plan.is_active else "activado"
            QMessageBox.information(self, "Éxito", f"Plan {status} exitosamente")
        except Exception as e:
            logger.error(f"Error toggling plan status: {e}")
            QMessageBox.critical(self, "Error", f"Error al cambiar estado: {str(e)}")
            
    def refresh(self):
        """Refresh the view"""
        self.load_plans()


class PlanDialog(QDialog):
    """Dialog for adding/editing plans"""
    
    def __init__(self, parent=None, plan=None):
        super().__init__(parent)
        self.plan = plan
        self.setup_ui()
        if plan:
            self.load_plan_data()
            
    def setup_ui(self):
        """Setup dialog UI"""
        self.setWindowTitle("Agregar Plan" if not self.plan else "Editar Plan")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout()
        
        # Basic info group
        basic_group = QGroupBox("Información Básica")
        basic_layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Nombre del plan")
        basic_layout.addRow("Nombre: *", self.name_input)
        
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Descripción del plan")
        self.description_input.setMaximumHeight(80)
        basic_layout.addRow("Descripción:", self.description_input)
        
        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)
        
        # Financial info group
        financial_group = QGroupBox("Información Financiera")
        financial_layout = QFormLayout()
        
        # Subtotal
        self.subtotal_input = QDoubleSpinBox()
        self.subtotal_input.setPrefix(f"{DEFAULT_CURRENCY} ")
        self.subtotal_input.setMinimum(0.01)
        self.subtotal_input.setMaximum(999999.99)
        self.subtotal_input.setDecimals(2)
        self.subtotal_input.valueChanged.connect(self.calculate_total)
        financial_layout.addRow("Subtotal: *", self.subtotal_input)
        
        # IGV checkbox
        self.includes_igv_check = QCheckBox("Subtotal ya incluye IGV")
        self.includes_igv_check.toggled.connect(self.on_igv_toggle)
        financial_layout.addRow("", self.includes_igv_check)
        
        # IGV percentage
        self.igv_input = QDoubleSpinBox()
        self.igv_input.setSuffix(" %")
        self.igv_input.setMinimum(0)
        self.igv_input.setMaximum(100)
        self.igv_input.setDecimals(1)
        self.igv_input.setValue(DEFAULT_IGV)
        self.igv_input.valueChanged.connect(self.calculate_total)
        financial_layout.addRow("IGV:", self.igv_input)
        
        # Total (read-only)
        self.total_label = QLabel(f"{DEFAULT_CURRENCY} 0.00")
        self.total_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        financial_layout.addRow("Total:", self.total_label)
        
        financial_group.setLayout(financial_layout)
        layout.addWidget(financial_group)
        
        # Duration group
        duration_group = QGroupBox("Duración")
        duration_layout = QHBoxLayout()
        
        self.duration_quantity_input = QSpinBox()
        self.duration_quantity_input.setMinimum(1)
        self.duration_quantity_input.setMaximum(999)
        duration_layout.addWidget(self.duration_quantity_input)
        
        self.duration_unit_combo = QComboBox()
        self.duration_unit_combo.addItem("Días", DurationUnit.DAYS)
        self.duration_unit_combo.addItem("Semanas", DurationUnit.WEEKS)
        self.duration_unit_combo.addItem("Meses", DurationUnit.MONTHS)
        self.duration_unit_combo.addItem("Años", DurationUnit.YEARS)
        duration_layout.addWidget(self.duration_unit_combo)
        
        duration_layout.addStretch()
        duration_group.setLayout(duration_layout)
        layout.addWidget(duration_group)
        
        # Active checkbox
        self.active_check = QCheckBox("Plan Activo")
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
        
        # Calculate initial total
        self.calculate_total()
        
    def on_igv_toggle(self, checked):
        """Handle IGV checkbox toggle"""
        if checked:
            self.igv_input.setEnabled(False)
            self.igv_input.setToolTip("El subtotal ya incluye IGV")
        else:
            self.igv_input.setEnabled(True)
            self.igv_input.setToolTip("")
        self.calculate_total()
        
    def calculate_total(self):
        """Calculate and display total"""
        subtotal = self.subtotal_input.value()
        
        if self.includes_igv_check.isChecked():
            # Subtotal already includes IGV
            total = subtotal
        else:
            # Add IGV to subtotal
            igv_percentage = self.igv_input.value()
            igv_amount = subtotal * (igv_percentage / 100)
            total = subtotal + igv_amount
            
        self.total_label.setText(f"{DEFAULT_CURRENCY} {total:.2f}")
        
    def load_plan_data(self):
        """Load plan data into form"""
        self.name_input.setText(self.plan.name)
        self.description_input.setPlainText(self.plan.description or "")
        self.subtotal_input.setValue(self.plan.subtotal)
        self.includes_igv_check.setChecked(self.plan.includes_igv)
        self.igv_input.setValue(self.plan.igv_percentage)
        self.duration_quantity_input.setValue(self.plan.duration_quantity)
        
        # Set duration unit
        for i in range(self.duration_unit_combo.count()):
            if self.duration_unit_combo.itemData(i) == self.plan.duration_unit:
                self.duration_unit_combo.setCurrentIndex(i)
                break
                
        self.active_check.setChecked(self.plan.is_active)
        self.calculate_total()
        
    def get_data(self):
        """Get form data"""
        data = {
            'name': self.name_input.text().strip(),
            'description': self.description_input.toPlainText().strip() or None,
            'subtotal': self.subtotal_input.value(),
            'includes_igv': self.includes_igv_check.isChecked(),
            'igv_percentage': self.igv_input.value(),
            'duration_quantity': self.duration_quantity_input.value(),
            'duration_unit': self.duration_unit_combo.currentData(),
            'is_active': self.active_check.isChecked()
        }
        
        # Calculate total
        if data['includes_igv']:
            data['total'] = data['subtotal']
        else:
            igv_amount = data['subtotal'] * (data['igv_percentage'] / 100)
            data['total'] = data['subtotal'] + igv_amount
            
        return data
