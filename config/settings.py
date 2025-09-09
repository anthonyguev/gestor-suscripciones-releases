"""
Application Settings and Configuration
"""
import os
from pathlib import Path
from datetime import datetime

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RESOURCES_DIR = BASE_DIR / "resources"
REPORTS_DIR = BASE_DIR / "reports"
BACKUPS_DIR = BASE_DIR / "backups"

# Create directories if they don't exist
for directory in [DATA_DIR, RESOURCES_DIR, REPORTS_DIR, BACKUPS_DIR]:
    directory.mkdir(exist_ok=True)

# Database
DATABASE_URL = f"sqlite:///{DATA_DIR}/subscription_manager.db"
DATABASE_BACKUP_ENABLED = True
DATABASE_BACKUP_INTERVAL = 24  # hours

# Application Settings
APP_NAME = "Sistema de Gestión de Suscripciones"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Subscription Manager"
COMPANY_NAME = ""  # To be configured

# Financial Settings
DEFAULT_CURRENCY = "S/"
DEFAULT_IGV = 18.0  # Percentage
DEFAULT_PAYMENT_REMINDER_DAYS = 10
DEFAULT_SUBSCRIPTION_ALERT_DAYS = [7, 15, 30]

# UI Settings
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 800
THEME = "modern"  # modern, classic
FONT_FAMILY = "Segoe UI"
FONT_SIZE = 10

# File Upload Settings
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_IMAGE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
ALLOWED_DOCUMENT_EXTENSIONS = ['.pdf', '.doc', '.docx', '.xls', '.xlsx']

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = DATA_DIR / "app.log"
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5

# Security
SESSION_TIMEOUT = 30  # minutes
PASSWORD_MIN_LENGTH = 8
ENABLE_ENCRYPTION = True

# Default Lists
DEFAULT_PAYMENT_METHODS = [
    "Efectivo",
    "Transferencia Bancaria",
    "Yape",
    "Plin",
    "Tarjeta de Crédito",
    "Tarjeta de Débito"
]

DEFAULT_BANK_ACCOUNTS = [
    "BCP - Cuenta Ahorros",
    "BCP - Cuenta Corriente",
    "BBVA - Cuenta Ahorros",
    "BBVA - Cuenta Corriente",
    "Interbank - Cuenta Ahorros",
    "Scotiabank - Cuenta Ahorros"
]

DEFAULT_EXPENSE_CATEGORIES = [
    "Servicios",
    "Equipos",
    "Marketing",
    "Oficina",
    "Personal",
    "Impuestos",
    "Otros"
]

SUBSCRIPTION_STATES = [
    "Activa",
    "Pausada",
    "Cancelada",
    "Vencida"
]

PAYMENT_STATES = [
    "Pendiente",
    "Pagado",
    "Vencido",
    "Cancelado"
]

# Document Numbering
INVOICE_PREFIX = "F001"
RECEIPT_PREFIX = "B001"
INVOICE_START_NUMBER = 1
RECEIPT_START_NUMBER = 1

# Date Formats
DATE_FORMAT = "%d/%m/%Y"
DATETIME_FORMAT = "%d/%m/%Y %H:%M:%S"

# Backup Settings
BACKUP_TIME = "02:00"  # 2:00 AM
BACKUP_RETENTION_DAYS = 30
