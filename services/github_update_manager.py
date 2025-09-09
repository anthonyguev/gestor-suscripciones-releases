# -*- coding: utf-8 -*-
"""
Sistema de Actualizaciones usando GitHub Releases (GRATIS)
No requiere dominio propio - usa GitHub como servidor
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

from config.version import VERSION, BUILD_NUMBER

logger = logging.getLogger(__name__)

class GitHubUpdateChecker(QThread):
    """Thread para verificar actualizaciones en GitHub Releases"""
    update_available = pyqtSignal(dict)
    no_updates = pyqtSignal()
    error_occurred = pyqtSignal(str)
    
    def __init__(self, repo_owner, repo_name):
        super().__init__()
        self.repo_owner = repo_owner
        self.repo_name = repo_name
        self.api_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/releases/latest"
    
    def run(self):
        """Verifica si hay actualizaciones en GitHub"""
        try:
            logger.info(f"Verificando actualizaciones en GitHub: {self.repo_owner}/{self.repo_name}")
            
            response = requests.get(self.api_url, timeout=10)
            
            if response.status_code == 200:
                release_data = response.json()
                
                # Obtener información del release
                latest_version = release_data.get('tag_name', '').replace('v', '')
                release_name = release_data.get('name', '')
                release_notes = release_data.get('body', '')
                published_at = release_data.get('published_at', '')
                
                # Buscar el archivo ZIP en los assets
                download_url = None
                filename = None
                file_size = 0
                
                for asset in release_data.get('assets', []):
                    if asset['name'].endswith('.zip') and 'GestorSuscripciones' in asset['name']:
                        download_url = asset['browser_download_url']
                        filename = asset['name']
                        file_size = asset['size']
                        break
                
                if not download_url:
                    self.error_occurred.emit("No se encontró archivo de actualización")
                    return
                
                # Comparar versiones
                if self.is_newer_version(latest_version, VERSION):
                    logger.info(f"Actualización disponible: {latest_version}")
                    
                    update_info = {
                        'latest_version': latest_version,
                        'release_name': release_name,
                        'download_url': download_url,
                        'filename': filename,
                        'size_mb': round(file_size / (1024 * 1024), 1),
                        'changelog': self.parse_changelog(release_notes),
                        'published_at': published_at
                    }
                    
                    self.update_available.emit(update_info)
                else:
                    logger.info("No hay actualizaciones disponibles")
                    self.no_updates.emit()
                    
            elif response.status_code == 404:
                self.error_occurred.emit("Repositorio no encontrado o sin releases")
            else:
                self.error_occurred.emit(f"Error del servidor GitHub: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error de conexión con GitHub: {e}")
            self.error_occurred.emit(f"Error de conexión: {str(e)}")
        except Exception as e:
            logger.error(f"Error verificando actualizaciones: {e}")
            self.error_occurred.emit(f"Error inesperado: {str(e)}")
    
    def is_newer_version(self, new_version, current_version):
        """Compara versiones (formato x.y.z)"""
        def version_tuple(v):
            return tuple(map(int, v.split('.')))
        
        try:
            return version_tuple(new_version) > version_tuple(current_version)
        except:
            return False
    
    def parse_changelog(self, release_notes):
        """Extrae changelog del texto del release"""
        if not release_notes:
            return ["Mejoras y correcciones"]
        
        lines = release_notes.split('\n')
        changelog = []
        
        for line in lines:
            line = line.strip()
            if line.startswith('- ') or line.startswith('* '):
                changelog.append(line[2:])
            elif line.startswith('• '):
                changelog.append(line[2:])
            elif line and not line.startswith('#'):
                changelog.append(line)
        
        return changelog[:5] if changelog else ["Mejoras y correcciones"]

class GitHubUpdateManager:
    """Gestor de actualizaciones usando GitHub Releases"""
    
    def __init__(self, repo_owner, repo_name, parent_widget=None):
        self.repo_owner = repo_owner
        self.repo_name = repo_name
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
        """Inicia verificación automática cada 24 horas"""
        if self.settings.get('auto_check', True):
            # Verificar cada 24 horas
            self.check_timer.start(24 * 60 * 60 * 1000)
            
            # Verificar inmediatamente si ha pasado tiempo
            self.check_if_time_to_update()
    
    def check_if_time_to_update(self):
        """Verifica si es momento de buscar actualizaciones"""
        last_check = self.settings.get('last_check')
        if not last_check:
            self.check_for_updates_silent()
            return
        
        last_check_date = datetime.fromisoformat(last_check)
        if datetime.now() - last_check_date > timedelta(hours=24):
            self.check_for_updates_silent()
    
    def check_for_updates_manual(self):
        """Verificación manual de actualizaciones"""
        self.checker = GitHubUpdateChecker(self.repo_owner, self.repo_name)
        self.checker.update_available.connect(self.show_update_dialog)
        self.checker.no_updates.connect(self.show_no_updates)
        self.checker.error_occurred.connect(self.show_error)
        self.checker.start()
    
    def check_for_updates_silent(self):
        """Verificación silenciosa de actualizaciones"""
        self.settings['last_check'] = datetime.now().isoformat()
        self.save_settings()
        
        self.checker = GitHubUpdateChecker(self.repo_owner, self.repo_name)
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
        msg.setText(f"Nueva versión disponible: v{version}")
        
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
        """Descarga e instala la actualización desde GitHub"""
        download_url = update_info.get('download_url')
        filename = update_info.get('filename', 'update.zip')
        
        if not download_url:
            QMessageBox.warning(self.parent, "Error", "URL de descarga no disponible")
            return
        
        # Mostrar diálogo de progreso
        progress = QProgressDialog("Descargando actualización desde GitHub...", "Cancelar", 0, 100, self.parent)
        progress.setWindowTitle("Actualizando Sistema")
        progress.setModal(True)
        progress.show()
        
        # Iniciar descarga
        from services.update_manager import UpdateDownloader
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
            from services.update_manager import UpdateManager
            update_manager = UpdateManager()
            update_script = update_manager.create_update_script(update_path)
            
            # Mostrar mensaje de reinicio
            msg = QMessageBox(self.parent)
            msg.setWindowTitle("Instalación de Actualización")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText("La actualización se descargó correctamente desde GitHub.\n\n"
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
    
    def download_error(self, error_msg, progress_dialog):
        """Maneja errores de descarga"""
        progress_dialog.close()
        QMessageBox.critical(
            self.parent,
            "Error de Descarga",
            f"Error descargando actualización:\n{error_msg}"
        )

# Función para integrar en la aplicación principal
def setup_github_update_manager(main_window, repo_owner, repo_name):
    """Configura el sistema de actualizaciones con GitHub"""
    update_manager = GitHubUpdateManager(repo_owner, repo_name, main_window)
    update_manager.start_auto_check()
    return update_manager
