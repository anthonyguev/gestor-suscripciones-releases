# -*- coding: utf-8 -*-
"""
Script para generar release completo para GitHub
"""
import PyInstaller.__main__
import os
import shutil
import zipfile
from pathlib import Path
from config.version import VERSION

def build_release():
    """Construye el release completo para GitHub"""
    
    print(f"🚀 Generando release v{VERSION}...")
    
    # 1. Limpiar builds anteriores
    if os.path.exists("dist"):
        shutil.rmtree("dist")
    if os.path.exists("build"):
        shutil.rmtree("build")
    
    print("🧹 Limpiando builds anteriores...")
    
    # 2. Generar ejecutable con PyInstaller
    print("📦 Generando ejecutable...")
    PyInstaller.__main__.run([
        'main.py',
        '--name=GestorSuscripciones',
        '--windowed',  # Sin consola
        '--onedir',    # Un directorio con archivos
        '--add-data=config;config',
        '--add-data=data;data',
        '--add-data=views;views',
        '--add-data=models;models',
        '--add-data=controllers;controllers',
        '--add-data=services;services',
        '--hidden-import=PyQt6',
        '--hidden-import=playwright',
        '--hidden-import=sqlalchemy',
        '--hidden-import=requests',
        '--clean'
    ])
    
    # 3. Copiar archivos adicionales
    dist_path = Path("dist/GestorSuscripciones")
    
    print("📋 Copiando archivos adicionales...")
    
    # Copiar base de datos limpia
    if os.path.exists("data/subscription_manager.db"):
        shutil.copy2("data/subscription_manager.db", dist_path / "data/")
    
    # Crear README para el usuario
    readme_content = f"""
========================================
  SISTEMA DE GESTIÓN DE SUSCRIPCIONES
========================================

VERSIÓN: {VERSION}
FECHA: {datetime.now().strftime('%Y-%m-%d')}

INSTALACIÓN:
1. Ejecute "GestorSuscripciones.exe"
2. El sistema se iniciará automáticamente

FUNCIONALIDADES:
✅ Gestión de clientes y suscripciones
✅ Control de pagos y facturación
✅ Automatización con Qobo.pe
✅ Reportes financieros
✅ Dashboard ejecutivo
✅ Actualizaciones automáticas

REQUISITOS:
- Windows 10/11
- Conexión a internet (para Qobo y actualizaciones)

PRIMERA EJECUCIÓN:
- Se instalará Playwright automáticamente
- Puede tomar unos minutos la primera vez

SOPORTE:
- El sistema verifica actualizaciones automáticamente
- Menú Ayuda → Buscar Actualizaciones
"""
    
    with open(dist_path / "README.txt", "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    # 4. Crear ZIP para GitHub Release
    zip_filename = f"GestorSuscripciones_v{VERSION}.zip"
    zip_path = Path("dist") / zip_filename
    
    print(f"📦 Creando {zip_filename}...")
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(dist_path):
            for file in files:
                file_path = os.path.join(root, file)
                arc_name = os.path.relpath(file_path, dist_path.parent)
                zipf.write(file_path, arc_name)
    
    # 5. Mostrar información del release
    zip_size = os.path.getsize(zip_path) / (1024 * 1024)  # MB
    
    print("\n" + "="*50)
    print("✅ RELEASE GENERADO EXITOSAMENTE")
    print("="*50)
    print(f"📁 Archivo: {zip_filename}")
    print(f"📏 Tamaño: {zip_size:.1f} MB")
    print(f"📍 Ubicación: {zip_path.absolute()}")
    print("\n🚀 PRÓXIMOS PASOS:")
    print("1. Ir a: https://github.com/anthonyguev/gestor-suscripciones-releases")
    print("2. Clic en 'Releases' → 'Create a new release'")
    print(f"3. Tag: v{VERSION}")
    print(f"4. Title: Versión {VERSION}")
    print("5. Subir el archivo ZIP generado")
    print("6. Publish release")
    print("\n✨ ¡Los usuarios recibirán la notificación automáticamente!")
    
    return zip_path

if __name__ == "__main__":
    from datetime import datetime
    build_release()
