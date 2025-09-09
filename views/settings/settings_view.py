"""
Settings View
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTabWidget, QScrollArea
)
from PyQt6.QtCore import Qt
from .qobo_settings import QoboSettingsView

class SettingsView(QWidget):
    """Settings view"""
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the UI"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("⚙️ Configuración")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold; padding: 20px;")
        layout.addWidget(title)
        
        # Tab widget para diferentes configuraciones
        self.tabs = QTabWidget()
        
        # Tab de configuración Qobo
        self.qobo_settings = QoboSettingsView()
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.qobo_settings)
        scroll_area.setWidgetResizable(True)
        self.tabs.addTab(scroll_area, "🌐 Cuenta Qobo")
        
        # Placeholder para otras configuraciones
        placeholder = QLabel("Otras configuraciones próximamente...")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tabs.addTab(placeholder, "🔧 General")
        
        layout.addWidget(self.tabs)
        self.setLayout(layout)
        
    def create_general_tab(self):
        """Create general settings tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Company info
        company_group = QGroupBox("Información de la Empresa")
        company_layout = QFormLayout()
        
        self.company_name = QLineEdit(APP_NAME)
        company_layout.addRow("Nombre:", self.company_name)
        
        self.company_ruc = QLineEdit()
        company_layout.addRow("RUC:", self.company_ruc)
        
        self.company_address = QTextEdit()
        self.company_address.setMaximumHeight(60)
        company_layout.addRow("Dirección:", self.company_address)
        
        company_group.setLayout(company_layout)
        layout.addWidget(company_group)
        
        # System settings
        system_group = QGroupBox("Configuración del Sistema")
        system_layout = QFormLayout()
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Claro", "Oscuro", "Automático"])
        system_layout.addRow("Tema:", self.theme_combo)
        
        self.language_combo = QComboBox()
        self.language_combo.addItems(["Español", "English"])
        system_layout.addRow("Idioma:", self.language_combo)
        
        self.auto_backup = QCheckBox("Respaldo automático diario")
        self.auto_backup.setChecked(True)
        system_layout.addRow("", self.auto_backup)
        
        system_group.setLayout(system_layout)
        layout.addWidget(system_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
        
    def create_financial_tab(self):
        """Create financial settings tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Tax settings
        tax_group = QGroupBox("Configuración de Impuestos")
        tax_layout = QFormLayout()
        
        self.igv_rate = QSpinBox()
        self.igv_rate.setSuffix(" %")
        self.igv_rate.setValue(int(DEFAULT_IGV))
        self.igv_rate.setRange(0, 100)
        tax_layout.addRow("IGV:", self.igv_rate)
        
        self.currency = QLineEdit(DEFAULT_CURRENCY)
        self.currency.setMaximumWidth(100)
        tax_layout.addRow("Moneda:", self.currency)
        
        tax_group.setLayout(tax_layout)
        layout.addWidget(tax_group)
        
        # Invoice settings
        invoice_group = QGroupBox("Configuración de Comprobantes")
        invoice_layout = QFormLayout()
        
        self.invoice_prefix = QLineEdit(INVOICE_PREFIX)
        invoice_layout.addRow("Prefijo Factura:", self.invoice_prefix)
        
        self.invoice_start = QSpinBox()
        self.invoice_start.setRange(1, 999999)
        self.invoice_start.setValue(INVOICE_START_NUMBER)
        invoice_layout.addRow("Número Inicial:", self.invoice_start)
        
        self.receipt_prefix = QLineEdit(RECEIPT_PREFIX)
        invoice_layout.addRow("Prefijo Boleta:", self.receipt_prefix)
        
        self.receipt_start = QSpinBox()
        self.receipt_start.setRange(1, 999999)
        self.receipt_start.setValue(RECEIPT_START_NUMBER)
        invoice_layout.addRow("Número Inicial:", self.receipt_start)
        
        invoice_group.setLayout(invoice_layout)
        layout.addWidget(invoice_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
        
    def create_backup_tab(self):
        """Create backup settings tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Backup settings
        backup_group = QGroupBox("Configuración de Respaldos")
        backup_layout = QVBoxLayout()
        
        # Auto backup
        self.auto_backup_enabled = QCheckBox("Habilitar respaldo automático")
        self.auto_backup_enabled.setChecked(True)
        backup_layout.addWidget(self.auto_backup_enabled)
        
        # Backup frequency
        freq_layout = QHBoxLayout()
        freq_layout.addWidget(QLabel("Frecuencia:"))
        self.backup_frequency = QComboBox()
        self.backup_frequency.addItems(["Diario", "Semanal", "Mensual"])
        freq_layout.addWidget(self.backup_frequency)
        freq_layout.addStretch()
        backup_layout.addLayout(freq_layout)
        
        # Backup retention
        retention_layout = QHBoxLayout()
        retention_layout.addWidget(QLabel("Mantener últimos:"))
        self.backup_retention = QSpinBox()
        self.backup_retention.setRange(1, 365)
        self.backup_retention.setValue(30)
        self.backup_retention.setSuffix(" días")
        retention_layout.addWidget(self.backup_retention)
        retention_layout.addStretch()
        backup_layout.addLayout(retention_layout)
        
        backup_group.setLayout(backup_layout)
        layout.addWidget(backup_group)
        
        # Manual backup
        manual_group = QGroupBox("Respaldo Manual")
        manual_layout = QVBoxLayout()
        
        backup_now_button = QPushButton("💾 Crear Respaldo Ahora")
        backup_now_button.clicked.connect(self.create_backup_now)
        manual_layout.addWidget(backup_now_button)
        
        restore_button = QPushButton("📂 Restaurar desde Respaldo")
        restore_button.clicked.connect(self.restore_backup)
        manual_layout.addWidget(restore_button)
        
        manual_group.setLayout(manual_layout)
        layout.addWidget(manual_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
        
    def create_users_tab(self):
        """Create users management tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # User management info
        info_label = QLabel(
            "La gestión completa de usuarios incluye:\n"
            "• Crear, editar y eliminar usuarios\n"
            "• Asignar roles y permisos\n"
            "• Configurar accesos por módulo\n"
            "• Historial de actividad por usuario"
        )
        info_label.setStyleSheet("padding: 20px; background-color: #f0f0f0; border-radius: 5px;")
        layout.addWidget(info_label)
        
        # Change password
        password_group = QGroupBox("Cambiar Contraseña")
        password_layout = QFormLayout()
        
        self.current_password = QLineEdit()
        self.current_password.setEchoMode(QLineEdit.EchoMode.Password)
        password_layout.addRow("Contraseña Actual:", self.current_password)
        
        self.new_password = QLineEdit()
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        password_layout.addRow("Nueva Contraseña:", self.new_password)
        
        self.confirm_password = QLineEdit()
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        password_layout.addRow("Confirmar:", self.confirm_password)
        
        change_password_button = QPushButton("Cambiar Contraseña")
        change_password_button.clicked.connect(self.change_password)
        password_layout.addRow("", change_password_button)
        
        password_group.setLayout(password_layout)
        layout.addWidget(password_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
        
    def save_settings(self):
        """Save settings"""
        QMessageBox.information(self, "Configuración", 
            "Configuración guardada exitosamente\n(Funcionalidad completa en desarrollo)")
        
    def create_backup_now(self):
        """Create backup now"""
        try:
            from utils.backup import create_backup
            backup_path = create_backup()
            QMessageBox.information(self, "Respaldo Exitoso", 
                f"Respaldo creado en:\n{backup_path}")
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
            QMessageBox.critical(self, "Error", f"Error al crear respaldo: {str(e)}")
            
    def restore_backup(self):
        """Restore from backup"""
        QMessageBox.information(self, "Restaurar", 
            "Funcionalidad de restauración - En desarrollo")
            
    def change_password(self):
        """Change user password"""
        QMessageBox.information(self, "Cambiar Contraseña", 
            "Funcionalidad de cambio de contraseña - En desarrollo")
        
    def refresh(self):
        """Refresh the view"""
        pass
