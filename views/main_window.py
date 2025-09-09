"""
Main Application Window
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QFrame, QPushButton, QStackedWidget, QSplitter, QMenuBar, QMenu,
                             QTreeWidget, QTreeWidgetItem, QMessageBox, QStatusBar)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QPixmap, QAction, QIcon
from config.settings import APP_NAME, APP_VERSION
from datetime import datetime
import logging

# Import views
from .dashboard.dashboard_view import DashboardView
from .clients.client_view import ClientView
from .plans.plan_view import PlanView
from .subscriptions.subscription_view import SubscriptionView
from .payments.payment_view import PaymentView
from .providers.provider_view import ProviderView
from .expenses.expense_view import ExpenseView
from .settings.settings_view import SettingsView
from .reports.balance_report import BalanceReportView
from .reports.overdue_clients_report import OverdueClientsReportView
from .reports.projections_report import ProjectionsReportView

logger = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data  # Now a dictionary instead of User object
        self.current_view = None
        self.dashboard_view = DashboardView()
        self.client_view = ClientView()
        self.plan_view = PlanView()
        self.subscription_view = SubscriptionView()
        self.payment_view = PaymentView()
        self.provider_view = ProviderView()
        self.expense_view = ExpenseView()
        self.settings_view = SettingsView()
        self.balance_report_view = BalanceReportView()
        self.overdue_report_view = OverdueClientsReportView()
        self.projections_view = ProjectionsReportView()
        self.setup_ui()
        self.setup_update_system()
        self.load_dashboard()
        
    def setup_ui(self):
        """Setup the main window UI"""
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Create sidebar
        self.sidebar = self.create_sidebar()
        splitter.addWidget(self.sidebar)
        
        # Create content area
        self.content_stack = QStackedWidget()
        self.content_stack.setFrameStyle(QFrame.Shape.StyledPanel)
        splitter.addWidget(self.content_stack)
        
        # Set splitter sizes
        splitter.setSizes([250, 1150])
        
        main_layout.addWidget(splitter)
        
        # Create toolbar
        self.create_toolbar()
        
        # Create status bar
        self.create_statusbar()
        
        # Setup views
        self.setup_views()
        
    def create_sidebar(self):
        """Create sidebar navigation"""
        sidebar = QTreeWidget()
        sidebar.setHeaderHidden(True)
        sidebar.setMinimumWidth(200)
        sidebar.setMaximumWidth(350)
        
        # Style the sidebar
        sidebar.setStyleSheet("""
            QTreeWidget {
                background-color: #2c3e50;
                color: white;
                border: none;
                font-size: 12px;
            }
            QTreeWidget::item {
                padding: 8px;
                border-radius: 4px;
                margin: 2px;
            }
            QTreeWidget::item:hover {
                background-color: #34495e;
            }
            QTreeWidget::item:selected {
                background-color: #3498db;
            }
        """)
        
        # Create menu items
        dashboard_item = QTreeWidgetItem(sidebar, ["📊 Dashboard"])
        
        # Clients section
        clients_section = QTreeWidgetItem(sidebar, ["👥 Clientes y Suscripciones"])
        clients_section.setExpanded(True)
        QTreeWidgetItem(clients_section, ["Clientes"])
        QTreeWidgetItem(clients_section, ["Planes"])
        QTreeWidgetItem(clients_section, ["Suscripciones"])
        
        # Payments section
        payments_item = QTreeWidgetItem(sidebar, ["💰 Pagos"])
        QTreeWidgetItem(payments_item, ["Pendientes"])
        QTreeWidgetItem(payments_item, ["Vencidos"])
        QTreeWidgetItem(payments_item, ["Realizados"])
        
        # Expenses section
        expenses_section = QTreeWidgetItem(sidebar, ["📋 Gastos"])
        expenses_section.setExpanded(True)
        QTreeWidgetItem(expenses_section, ["Proveedores"])
        QTreeWidgetItem(expenses_section, ["Gastos"])
        
        # Reports section
        reports_section = QTreeWidgetItem(sidebar, ["📈 Reportes"])
        QTreeWidgetItem(reports_section, ["Balance General"])
        QTreeWidgetItem(reports_section, ["Clientes en Mora"])
        QTreeWidgetItem(reports_section, ["Proyecciones"])
        
        # Settings
        settings_item = QTreeWidgetItem(sidebar, ["⚙️ Configuración"])
        
        # Connect selection change
        sidebar.itemClicked.connect(self.on_sidebar_item_clicked)
        
        return sidebar
    
    def create_toolbar(self):
        """Create toolbar"""
        toolbar = self.addToolBar("Herramientas")
        toolbar.setMovable(False)
        
        # Add actions
        refresh_action = QAction("🔄 Actualizar", self)
        refresh_action.triggered.connect(self.refresh_current_view)
        toolbar.addAction(refresh_action)
        
        toolbar.addSeparator()
        
        backup_action = QAction("💾 Respaldar", self)
        backup_action.triggered.connect(self.create_backup)
        toolbar.addAction(backup_action)
        
        toolbar.addSeparator()
        
        logout_action = QAction("🚪 Cerrar Sesión", self)
        logout_action.triggered.connect(self.logout)
        toolbar.addAction(logout_action)
        
    def create_statusbar(self):
        """Create status bar"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        
        # User info
        user_label = QLabel(f"👤 Usuario: {self.user_data.get('full_name') or self.user_data.get('username')}")
        self.statusbar.addWidget(user_label)
        
        # Separator
        self.statusbar.addPermanentWidget(QLabel(" | "))
        
        # Date and time
        self.datetime_label = QLabel()
        self.statusbar.addPermanentWidget(self.datetime_label)
        
        # Update datetime every second
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_datetime)
        self.timer.start(1000)
        self.update_datetime()
    
    def update_datetime(self):
        """Update the datetime in statusbar"""
        current_datetime = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self.datetime_label.setText(f"📅 {current_datetime}")
    
    def setup_update_system(self):
        """Configura el sistema de actualizaciones"""
        try:
            from services.github_update_manager import setup_github_update_manager
            self.update_manager = setup_github_update_manager(
                self, 
                "anthonyguev",  # Tu usuario de GitHub
                "gestor-suscripciones-releases"  # Nombre del repo
            )
            logger.info("Sistema de actualizaciones GitHub configurado")
        except ImportError as e:
            logger.warning(f"Sistema de actualizaciones no disponible: {e}")
            self.update_manager = None
    
    def check_for_updates(self):
        """Verifica actualizaciones manualmente"""
        if self.update_manager:
            self.update_manager.check_for_updates_manual()
        else:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(
                self, 
                "Actualizaciones", 
                "Sistema de actualizaciones no disponible"
            )
    
    def show_about(self):
        """Muestra información de la aplicación"""
        from PyQt6.QtWidgets import QMessageBox
        from config.version import get_version_string, BUILD_DATE
        
        QMessageBox.about(
            self,
            "Acerca de",
            f"{get_version_string()}\n\n"
            f"Fecha de compilación: {BUILD_DATE}\n"
            f"Sistema completo de gestión de suscripciones\n"
            f"con facturación automática Qobo.pe\n\n"
            f"© 2025 Tu Empresa"
        )
    
    def create_menu_bar(self):
        """Crea la barra de menú con opciones de actualización"""
        menubar = self.menuBar()
        
        # Menú Ayuda
        help_menu = menubar.addMenu('Ayuda')
        
        # Acción para verificar actualizaciones
        check_updates_action = QAction('Buscar Actualizaciones...', self)
        check_updates_action.triggered.connect(self.check_for_updates)
        help_menu.addAction(check_updates_action)
        
        help_menu.addSeparator()
        
        # Acción para mostrar información de versión
        about_action = QAction('Acerca de...', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_views(self):
        """Setup all views"""
        # Add all views to content stack
        self.content_stack.addWidget(self.dashboard_view)
        self.content_stack.addWidget(self.client_view)
        self.content_stack.addWidget(self.plan_view)
        self.content_stack.addWidget(self.subscription_view)
        self.content_stack.addWidget(self.payment_view)
        self.content_stack.addWidget(self.provider_view)
        self.content_stack.addWidget(self.expense_view)
        self.content_stack.addWidget(self.settings_view)
        self.content_stack.addWidget(self.balance_report_view)
        self.content_stack.addWidget(self.overdue_report_view)
        self.content_stack.addWidget(self.projections_view)
        
    def on_sidebar_item_clicked(self, item, column):
        """Handle sidebar item click"""
        item_text = item.text(0)
        logger.info(f"Sidebar clicked - Original text: '{item_text}'")
        
        # Check if this is a parent item with children
        if item.childCount() > 0:
            logger.info(f"'{item_text}' is a parent item with {item.childCount()} children - ignoring click")
            return
        
        # For child items, just use the item text as is
        parent_item = item.parent()
        if parent_item:
            # Child items already have full text like "Pagos Pendientes"
            # No need to combine with parent
            logger.info(f"Child item text: '{item_text}'")
        else:
            # For top-level items, just remove emoji
            item_text = item_text.split(' ', 1)[-1] if ' ' in item_text else item_text
            logger.info(f"Top-level item processed text: '{item_text}'")
        
        view_map = {
            "Dashboard": self.dashboard_view,
            "Clientes": self.client_view,
            "Planes": self.plan_view,
            "Suscripciones": self.subscription_view,
            "Pendientes": self.payment_view,
            "Vencidos": self.payment_view,
            "Realizados": self.payment_view,
            "Proveedores": self.provider_view,
            "Gastos": self.expense_view,
            "Balance General": self.balance_report_view,
            "Clientes en Mora": self.overdue_report_view,
            "Proyecciones": self.projections_view,
            "Configuración": self.settings_view,
        }
        
        logger.info(f"View map keys: {list(view_map.keys())}")
        logger.info(f"Looking for: '{item_text}'")
        
        if item_text in view_map:
            logger.info(f"Found '{item_text}' in view_map")
            if view_map[item_text] is None:
                logger.info(f"'{item_text}' is not implemented (None)")
                # Show message for not implemented features
                QMessageBox.information(self, "Módulo de Reportes", 
                    f"El reporte '{item_text}' está en desarrollo.\n"
                    "Próximamente estará disponible.")
                return
                
        logger.info(f"Switching to view for '{item_text}'")
        self.current_view = view_map[item_text]
        self.content_stack.setCurrentWidget(self.current_view)
            
        # Special handling for payment views
        if item_text == "Pendientes":
            self.payment_view.show_pending_payments()
        elif item_text == "Vencidos":
            self.payment_view.show_overdue_payments()
        elif item_text == "Realizados":
            logger.info("Showing paid payments tab")
            self.payment_view.show_paid()
            
        # Refresh the view
        if hasattr(self.current_view, 'refresh'):
            logger.info(f"Refreshing view for '{item_text}'")
            if hasattr(self.current_view, 'refresh'):
                logger.info(f"Refreshing view for '{item_text}'")
                self.current_view.refresh()
        else:
            logger.warning(f"'{item_text}' NOT found in view_map")
                
    def load_dashboard(self):
        """Load dashboard view"""
        self.content_stack.setCurrentWidget(self.dashboard_view)
        self.current_view = self.dashboard_view
        
    def refresh_current_view(self):
        """Refresh current view"""
        if self.current_view and hasattr(self.current_view, 'refresh'):
            self.current_view.refresh()
            
    def create_backup(self):
        """Create database backup"""
        try:
            from utils.backup import create_backup
            backup_path = create_backup()
            QMessageBox.information(self, "Backup Exitoso", 
                f"Backup creado en:\n{backup_path}")
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
            QMessageBox.critical(self, "Error", f"Error al crear backup: {str(e)}")
            
    def logout(self):
        """Logout current user"""
        reply = QMessageBox.question(
            self,
            "Cerrar Sesión",
            "¿Está seguro que desea cerrar sesión?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            logger.info(f"User {self.user_data.get('username')} logged out")
            self.close()
            
            # Restart application to show login
            import sys
            from PyQt6.QtCore import QProcess
            QProcess.startDetached(sys.executable, sys.argv)
            
    def closeEvent(self, event):
        """Handle window close event"""
        reply = QMessageBox.question(
            self,
            "Salir",
            "¿Está seguro que desea salir de la aplicación?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            event.accept()
        else:
            event.ignore()
