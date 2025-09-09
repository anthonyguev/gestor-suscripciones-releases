# -*- coding: utf-8 -*-
"""
Sistema de Versionado y Actualizaciones
"""
from datetime import datetime

# Información de versión actual
VERSION = "1.0.0"
BUILD_DATE = "2025-09-09"
BUILD_NUMBER = 1

# URL del servidor de actualizaciones
UPDATE_SERVER_URL = "https://tu-servidor.com/api"  # Cambiar por tu servidor real
UPDATE_CHECK_INTERVAL = 24  # Horas entre verificaciones

# Información de la aplicación
APP_NAME = "Sistema de Gestión de Suscripciones"
APP_DESCRIPTION = "Sistema completo con facturación automática Qobo"
COMPANY_NAME = "Tu Empresa"

# Changelog
CHANGELOG = {
    "1.0.0": [
        "Lanzamiento inicial",
        "Gestión completa de clientes y suscripciones", 
        "Automatización de facturación con Qobo.pe",
        "Reportes financieros y dashboard",
        "Sistema de pagos y control de mora"
    ]
}

def get_version_info():
    """Retorna información completa de la versión"""
    return {
        "version": VERSION,
        "build_date": BUILD_DATE,
        "build_number": BUILD_NUMBER,
        "app_name": APP_NAME,
        "description": APP_DESCRIPTION
    }

def get_version_string():
    """Retorna string de versión para mostrar en UI"""
    return f"{APP_NAME} v{VERSION} (Build {BUILD_NUMBER})"
