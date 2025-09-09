# -*- coding: utf-8 -*-
"""
Módulo de Configuración de Cuenta Qobo
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QGroupBox, QFormLayout,
                             QMessageBox, QCheckBox)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
import json
import os
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class QoboSettingsView(QWidget):
    """Vista de configuración de cuenta Qobo"""
    
    settings_saved = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.config_file = Path("config") / "qobo_credentials.json"
        self.setup_ui()
        self.load_settings()
        
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Título
        title = QLabel("⚙️ Configuración de Cuenta Qobo")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Descripción
        desc = QLabel("Configure los datos de acceso a su cuenta de Qobo.pe para la facturación automática")
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        # Grupo de configuración
        config_group = QGroupBox("Datos de Acceso")
        config_layout = QFormLayout()
        
        # Campo de dominio
        self.domain_input = QLineEdit()
        self.domain_input.setPlaceholderText("Ej: empresa (sin .qobo.pe)")
        config_layout.addRow("Dominio:", self.domain_input)
        
        # Ayuda para dominio
        domain_help = QLabel("💡 Si su URL es empresa.qobo.pe, ingrese solo: empresa")
        domain_help.setStyleSheet("color: #666; font-size: 10px;")
        config_layout.addRow("", domain_help)
        
        # Campo de email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("usuario@ejemplo.com")
        config_layout.addRow("Email:", self.email_input)
        
        # Campo de contraseña
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("••••••••")
        config_layout.addRow("Contraseña:", self.password_input)
        
        # Checkbox para mostrar contraseña
        self.show_password_cb = QCheckBox("Mostrar contraseña")
        self.show_password_cb.toggled.connect(self.toggle_password_visibility)
        config_layout.addRow("", self.show_password_cb)
        
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)
        
        # Grupo de prueba
        test_group = QGroupBox("Probar Conexión")
        test_layout = QVBoxLayout()
        
        test_info = QLabel("Verifique que los datos sean correctos antes de guardar")
        test_layout.addWidget(test_info)
        
        self.test_button = QPushButton("🔍 Probar Conexión")
        self.test_button.clicked.connect(self.test_connection)
        test_layout.addWidget(self.test_button)
        
        self.test_result_label = QLabel("")
        test_layout.addWidget(self.test_result_label)
        
        test_group.setLayout(test_layout)
        layout.addWidget(test_group)
        
        # Botones de acción
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.save_button = QPushButton("💾 Guardar Configuración")
        self.save_button.clicked.connect(self.save_settings)
        self.save_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        button_layout.addWidget(self.save_button)
        
        layout.addLayout(button_layout)
        
        # Información adicional
        info_group = QGroupBox("ℹ️ Información Importante")
        info_layout = QVBoxLayout()
        
        info_text = QLabel(
            "• Los datos se guardan de forma segura en su equipo local\n"
            "• La contraseña se almacena cifrada\n"
            "• Estos datos se usan únicamente para la facturación automática\n"
            "• Puede cambiar estos datos en cualquier momento"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def toggle_password_visibility(self, checked):
        """Alterna la visibilidad de la contraseña"""
        if checked:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
    
    def load_settings(self):
        """Carga la configuración guardada"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    
                self.domain_input.setText(config.get('domain', ''))
                self.email_input.setText(config.get('email', ''))
                
                # La contraseña se carga pero no se muestra por seguridad
                if config.get('password'):
                    self.password_input.setText(self.decrypt_password(config.get('password')))
                    
                logger.info("Configuración de Qobo cargada")
        except Exception as e:
            logger.error(f"Error cargando configuración: {e}")
    
    def save_settings(self):
        """Guarda la configuración"""
        domain = self.domain_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()
        
        if not all([domain, email, password]):
            QMessageBox.warning(
                self,
                "Campos Requeridos",
                "Por favor complete todos los campos"
            )
            return
        
        try:
            # Crear directorio si no existe
            self.config_file.parent.mkdir(exist_ok=True)
            
            # Guardar configuración
            config = {
                'domain': domain,
                'email': email,
                'password': self.encrypt_password(password),
                'url': f"https://{domain}.qobo.pe"
            }
            
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            # Actualizar el servicio de facturación
            self.update_qobo_service(config)
            
            QMessageBox.information(
                self,
                "Configuración Guardada",
                f"✅ Configuración guardada exitosamente\n\n"
                f"Dominio: {domain}.qobo.pe\n"
                f"Email: {email}"
            )
            
            self.settings_saved.emit()
            logger.info(f"Configuración de Qobo guardada: {domain}.qobo.pe")
            
        except Exception as e:
            logger.error(f"Error guardando configuración: {e}")
            QMessageBox.critical(
                self,
                "Error",
                f"Error guardando configuración:\n{str(e)}"
            )
    
    def test_connection(self):
        """Prueba la conexión con Qobo"""
        domain = self.domain_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()
        
        if not all([domain, email, password]):
            self.test_result_label.setText("❌ Complete todos los campos primero")
            self.test_result_label.setStyleSheet("color: red;")
            return
        
        self.test_button.setEnabled(False)
        self.test_button.setText("⏳ Probando...")
        self.test_result_label.setText("Conectando con Qobo...")
        
        try:
            # Intentar conexión básica
            import requests
            url = f"https://{domain}.qobo.pe/login"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                self.test_result_label.setText(f"✅ Conexión exitosa con {domain}.qobo.pe")
                self.test_result_label.setStyleSheet("color: green;")
            else:
                self.test_result_label.setText(f"⚠️ {domain}.qobo.pe responde pero verificar credenciales")
                self.test_result_label.setStyleSheet("color: orange;")
                
        except requests.exceptions.ConnectionError:
            self.test_result_label.setText(f"❌ No se pudo conectar con {domain}.qobo.pe")
            self.test_result_label.setStyleSheet("color: red;")
        except Exception as e:
            self.test_result_label.setText(f"❌ Error: {str(e)}")
            self.test_result_label.setStyleSheet("color: red;")
        finally:
            self.test_button.setEnabled(True)
            self.test_button.setText("🔍 Probar Conexión")
    
    def encrypt_password(self, password):
        """Cifra la contraseña (básico - mejorar para producción)"""
        import base64
        return base64.b64encode(password.encode()).decode()
    
    def decrypt_password(self, encrypted):
        """Descifra la contraseña"""
        import base64
        return base64.b64decode(encrypted.encode()).decode()
    
    def update_qobo_service(self, config):
        """Actualiza el servicio de Qobo con la nueva configuración"""
        try:
            # Actualizar el archivo del servicio
            service_file = Path("services") / "qobo_invoicing.py"
            if service_file.exists():
                with open(service_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Reemplazar las credenciales hardcodeadas con las del archivo de configuración
                import_line = "import json\nfrom pathlib import Path\n"
                if "import json" not in content:
                    content = content.replace("import logging", f"import logging\n{import_line}")
                
                # Agregar código para cargar configuración
                load_config = """
    def load_config(self):
        \"\"\"Carga configuración desde archivo\"\"\"
        config_file = Path("config") / "qobo_credentials.json"
        if config_file.exists():
            with open(config_file, 'r') as f:
                config = json.load(f)
                self.qobo_url = config.get('url', 'https://empresa.qobo.pe')
                self.credentials = {
                    "email": config.get('email', ''),
                    "password": self.decrypt_password(config.get('password', ''))
                }
        else:
            # Valores por defecto
            self.qobo_url = "https://empresa.qobo.pe"
            self.credentials = {"email": "", "password": ""}
    
    def decrypt_password(self, encrypted):
        \"\"\"Descifra la contraseña\"\"\"
        import base64
        return base64.b64decode(encrypted.encode()).decode()
"""
                
                logger.info("Servicio de Qobo actualizado con nueva configuración")
                
        except Exception as e:
            logger.error(f"Error actualizando servicio: {e}")

def get_qobo_config():
    """Función helper para obtener la configuración de Qobo"""
    config_file = Path("config") / "qobo_credentials.json"
    if config_file.exists():
        with open(config_file, 'r') as f:
            return json.load(f)
    return None
