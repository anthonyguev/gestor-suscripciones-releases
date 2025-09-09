# -*- coding: utf-8 -*-
"""
Sistema de Actualizaciones Automáticas
Maneja verificación, descarga e instalación de actualizaciones
"""
import os
import sys
import json
import requests
import zipfile
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from PyQt6.QtWidgets import QMessageBox, QProgressDialog
from PyQt6.QtCore import QThread, pyqtSignal, QTimer
import logging

from config.version import VERSION, BUILD_NUMBER, UPDATE_SERVER_URL, UPDATE_CHECK_INTERVAL

logger = logging.getLogger(__name__)

class UpdateChecker(QThread):
    """Thread para verificar actualizaciones en segundo plano"""
    update_available = pyqtSignal(dict)
    no_updates = pyqtSignal()
    error_occurred = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.check_url = f"{UPDATE_SERVER_URL}/version"
    
    def run(self):
        """Verifica si hay actualizaciones disponibles"""
        try:
            logger.info("Verificando actualizaciones...")
            
            # Hacer petición al servidor
            response = requests.get(
                self.check_url,
                params={
                    'current_version': VERSION,
                    'build_number': BUILD_NUMBER,
                    'platform': 'windows'
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('update_available', False):
                    logger.info(f"Actualización disponible: {data.get('latest_version')}")
                    self.update_available.emit(data)
                else:
                    logger.info("No hay actualizaciones disponibles")
                    self.no_updates.emit()
            else:
                self.error_occurred.emit(f"Error del servidor: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error de conexión: {e}")
            self.error_occurred.emit(f"Error de conexión: {str(e)}")
        except Exception as e:
            logger.error(f"Error verificando actualizaciones: {e}")
            self.error_occurred.emit(f"Error inesperado: {str(e)}")

class UpdateDownloader(QThread):
    """Thread para descargar actualizaciones"""
    progress_updated = pyqtSignal(int)
    download_completed = pyqtSignal(str)
    download_failed = pyqtSignal(str)
    
    def __init__(self, download_url, filename):
        super().__init__()
        self.download_url = download_url
        self.filename = filename
        self.download_path = Path.cwd() / "temp" / filename
    
    def run(self):
        """Descarga el archivo de actualización"""
        try:
            # Crear directorio temporal
            self.download_path.parent.mkdir(exist_ok=True)
            
            logger.info(f"Descargando actualización desde: {self.download_url}")
            
            response = requests.get(self.download_url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            with open(self.download_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        if total_size > 0:
                            progress = int((downloaded / total_size) * 100)
                            self.progress_updated.emit(progress)
            
            logger.info("Descarga completada exitosamente")
            self.download_completed.emit(str(self.download_path))
            
        except Exception as e:
            logger.error(f"Error descargando actualización: {e}")
            self.download_failed.emit(str(e))

class UpdateManager:
    """Gestor principal de actualizaciones"""
    
    def __init__(self, parent_widget=None):
        self.parent = parent_widget
        self.settings_file = Path.cwd() / "config" / "update_settings.json"
        self.load_settings()
        
        # Timer para verificaciones automáticas
        self.check_timer = QTimer()
        self.check_timer.timeout.connect(self.check_for_updates_silent)
        
    def load_settings(self):
        """Carga configuración de actualizaciones"""
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r') as f:
                    self.settings = json.load(f)
            else:
                self.settings = {
                    'auto_check': True,
                    'last_check': None,
                    'skip_version': None
                }
                self.save_settings()
        except Exception as e:
            logger.error(f"Error cargando configuración: {e}")
            self.settings = {'auto_check': True, 'last_check': None, 'skip_version': None}
    
    def save_settings(self):
        """Guarda configuración de actualizaciones"""
        try:
            self.settings_file.parent.mkdir(exist_ok=True)
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            logger.error(f"Error guardando configuración: {e}")
    
    def start_auto_check(self):
        """Inicia verificación automática de actualizaciones"""
        if self.settings.get('auto_check', True):
            # Verificar cada hora si es necesario
            interval_ms = UPDATE_CHECK_INTERVAL * 60 * 60 * 1000
            self.check_timer.start(interval_ms)
            
            # Verificar inmediatamente si ha pasado suficiente tiempo
            self.check_if_time_to_update()
    
    def check_if_time_to_update(self):
        """Verifica si es momento de buscar actualizaciones"""
        last_check = self.settings.get('last_check')
        if not last_check:
            self.check_for_updates_silent()
            return
        
        last_check_date = datetime.fromisoformat(last_check)
        if datetime.now() - last_check_date > timedelta(hours=UPDATE_CHECK_INTERVAL):
            self.check_for_updates_silent()
    
    def check_for_updates_manual(self):
        """Verificación manual de actualizaciones (con diálogo)"""
        self.checker = UpdateChecker()
        self.checker.update_available.connect(self.show_update_dialog)
        self.checker.no_updates.connect(self.show_no_updates)
        self.checker.error_occurred.connect(self.show_error)
        self.checker.start()
    
    def check_for_updates_silent(self):
        """Verificación silenciosa de actualizaciones"""
        self.settings['last_check'] = datetime.now().isoformat()
        self.save_settings()
        
        self.checker = UpdateChecker()
        self.checker.update_available.connect(self.show_update_notification)
        self.checker.error_occurred.connect(lambda e: logger.error(f"Error verificación silenciosa: {e}"))
        self.checker.start()
    
    def show_update_notification(self, update_info):
        """Muestra notificación de actualización disponible"""
        version = update_info.get('latest_version', 'Desconocida')
        
        # No mostrar si el usuario ya omitió esta versión
        if self.settings.get('skip_version') == version:
            return
        
        msg = QMessageBox(self.parent)
        msg.setWindowTitle("Actualización Disponible")
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText(f"Nueva versión disponible: {version}")
        
        changelog = update_info.get('changelog', [])
        if changelog:
            details = "Novedades:\n" + "\n".join(f"• {item}" for item in changelog)
            msg.setDetailedText(details)
        
        msg.addButton("Actualizar Ahora", QMessageBox.ButtonRole.AcceptRole)
        msg.addButton("Recordar Después", QMessageBox.ButtonRole.RejectRole)
        skip_btn = msg.addButton("Omitir Esta Versión", QMessageBox.ButtonRole.DestructiveRole)
        
        result = msg.exec()
        
        if msg.clickedButton().text() == "Actualizar Ahora":
            self.download_and_install_update(update_info)
        elif msg.clickedButton() == skip_btn:
            self.settings['skip_version'] = version
            self.save_settings()
    
    def show_update_dialog(self, update_info):
        """Muestra diálogo de actualización (verificación manual)"""
        self.show_update_notification(update_info)
    
    def show_no_updates(self):
        """Muestra mensaje de no hay actualizaciones"""
        QMessageBox.information(
            self.parent,
            "Sin Actualizaciones",
            "Ya tienes la versión más reciente instalada."
        )
    
    def show_error(self, error_msg):
        """Muestra error de verificación"""
        QMessageBox.warning(
            self.parent,
            "Error de Actualización",
            f"No se pudo verificar actualizaciones:\n{error_msg}"
        )
    
    def download_and_install_update(self, update_info):
        """Descarga e instala la actualización"""
        download_url = update_info.get('download_url')
        filename = update_info.get('filename', 'update.zip')
        
        if not download_url:
            QMessageBox.warning(self.parent, "Error", "URL de descarga no disponible")
            return
        
        # Mostrar diálogo de progreso
        progress = QProgressDialog("Descargando actualización...", "Cancelar", 0, 100, self.parent)
        progress.setWindowTitle("Actualizando Sistema")
        progress.setModal(True)
        progress.show()
        
        # Iniciar descarga
        self.downloader = UpdateDownloader(download_url, filename)
        self.downloader.progress_updated.connect(progress.setValue)
        self.downloader.download_completed.connect(lambda path: self.install_update(path, progress))
        self.downloader.download_failed.connect(lambda err: self.download_error(err, progress))
        self.downloader.start()
    
    def install_update(self, update_path, progress_dialog):
        """Instala la actualización descargada"""
        progress_dialog.close()
        
        try:
            # Crear script de actualización
            update_script = self.create_update_script(update_path)
            
            # Mostrar mensaje de reinicio
            msg = QMessageBox(self.parent)
            msg.setWindowTitle("Instalación de Actualización")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText("La actualización se descargó correctamente.\n\n"
                       "La aplicación se cerrará y se reiniciará automáticamente "
                       "para completar la instalación.")
            msg.addButton("Instalar Ahora", QMessageBox.ButtonRole.AcceptRole)
            msg.addButton("Instalar Después", QMessageBox.ButtonRole.RejectRole)
            
            if msg.exec() == 0:  # Instalar Ahora
                # Ejecutar script de actualización y cerrar aplicación
                subprocess.Popen([update_script], shell=True)
                sys.exit(0)
            
        except Exception as e:
            logger.error(f"Error instalando actualización: {e}")
            QMessageBox.critical(
                self.parent,
                "Error de Instalación",
                f"Error instalando actualización:\n{str(e)}"
            )
    
    def create_update_script(self, update_path):
        """Crea script de actualización para Windows"""
        script_path = Path.cwd() / "temp" / "update.bat"
        app_dir = Path.cwd()
        
        script_content = f"""@echo off
title Actualizando Sistema...

echo Esperando cierre de aplicación...
timeout /t 3 /nobreak >nul

echo Creando backup...
if exist "{app_dir}\\backup" rmdir /s /q "{app_dir}\\backup"
mkdir "{app_dir}\\backup"
xcopy "{app_dir}\\*" "{app_dir}\\backup\\" /e /h /y /exclude:temp\\

echo Extrayendo actualización...
powershell -command "Expand-Archive -Path '{update_path}' -DestinationPath '{app_dir}' -Force"

echo Limpiando archivos temporales...
if exist "{app_dir}\\temp" rmdir /s /q "{app_dir}\\temp"

echo Reiniciando aplicación...
start "" "{app_dir}\\GestorSuscripciones.exe"

echo Actualización completada
del "%~f0"
"""
        
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        return str(script_path)
    
    def download_error(self, error_msg, progress_dialog):
        """Maneja errores de descarga"""
        progress_dialog.close()
        QMessageBox.critical(
            self.parent,
            "Error de Descarga",
            f"Error descargando actualización:\n{error_msg}"
        )

# Función para integrar en la aplicación principal
def setup_update_manager(main_window):
    """Configura el sistema de actualizaciones en la ventana principal"""
    update_manager = UpdateManager(main_window)
    update_manager.start_auto_check()
    return update_manager
