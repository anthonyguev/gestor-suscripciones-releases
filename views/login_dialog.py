"""
Login Dialog
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QMessageBox, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QFont
from models.base import SessionLocal
from models.user import User
import logging

logger = logging.getLogger(__name__)

class LoginDialog(QDialog):
    """Login dialog for user authentication"""
    
    login_successful = pyqtSignal(object)  # Emits User object
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_data = None
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the login dialog UI"""
        self.setWindowTitle("Iniciar Sesión")
        self.setFixedSize(400, 250)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowCloseButtonHint)
        
        # Main layout
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("Sistema de Gestión de Suscripciones")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Username field
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Usuario")
        self.username_input.setMinimumHeight(35)
        layout.addWidget(self.username_input)
        
        # Password field
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Contraseña")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(35)
        layout.addWidget(self.password_input)
        
        # Remember me checkbox
        self.remember_check = QCheckBox("Recordarme")
        layout.addWidget(self.remember_check)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.login_button = QPushButton("Iniciar Sesión")
        self.login_button.setMinimumHeight(35)
        self.login_button.clicked.connect(self.handle_login)
        self.login_button.setDefault(True)
        
        self.cancel_button = QPushButton("Cancelar")
        self.cancel_button.setMinimumHeight(35)
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.login_button)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
        
        # Info label
        info_label = QLabel("Usuario por defecto: admin / admin123")
        info_label.setStyleSheet("color: gray; font-size: 10px;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_label)
        
        self.setLayout(layout)
        
        # Set default values for testing
        self.username_input.setText("admin")
        self.password_input.setText("admin123")
        
        # Connect Enter key to login
        self.password_input.returnPressed.connect(self.handle_login)
        
    def handle_login(self):
        """Handle login attempt"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(
                self, 
                "Error", 
                "Por favor ingrese usuario y contraseña"
            )
            return
        
        # Authenticate user
        db = SessionLocal()
        try:
            user = db.query(User).filter_by(username=username).first()
            
            if user and user.check_password(password):
                if not user.is_active:
                    QMessageBox.warning(
                        self,
                        "Error",
                        "Su cuenta está desactivada. Contacte al administrador."
                    )
                    return
                
                # Update last login
                user.update_last_login()
                db.commit()
                
                # Extract user data while session is active
                self.user_data = {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'full_name': user.full_name,
                    'roles': [role.name for role in user.roles]
                }
                
                logger.info(f"User {username} logged in successfully")
                
                self.accept()
            else:
                QMessageBox.critical(
                    self,
                    "Error de Autenticación",
                    "Usuario o contraseña incorrectos"
                )
                self.password_input.clear()
                self.password_input.setFocus()
                
        except Exception as e:
            logger.error(f"Login error: {e}")
            QMessageBox.critical(
                self,
                "Error",
                "Error al conectar con la base de datos"
            )
        finally:
            db.close()
    
    def get_user(self):
        """Get the authenticated user"""
        # Return user data as dictionary to avoid session issues
        return self.user_data
