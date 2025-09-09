#!/usr/bin/env python3
"""
Script para crear accesos directos del Sistema de Gestión de Suscripciones
"""
import os
import sys
import platform
from pathlib import Path

def crear_acceso_directo_windows():
    """Crear acceso directo en Windows"""
    try:
        import winshell
        from win32com.client import Dispatch
        
        # Rutas
        desktop = winshell.desktop()
        target = os.path.join(os.getcwd(), "main.py")
        icon = os.path.join(os.getcwd(), "icon.ico") if os.path.exists("icon.ico") else None
        
        # Crear acceso directo
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(os.path.join(desktop, "Gestor Suscripciones.lnk"))
        shortcut.Targetpath = sys.executable
        shortcut.Arguments = f'"{target}"'
        shortcut.WorkingDirectory = os.getcwd()
        shortcut.Description = "Sistema de Gestión de Suscripciones v1.0.0"
        if icon:
            shortcut.IconLocation = icon
        shortcut.save()
        
        print("✅ Acceso directo creado en el Escritorio")
        return True
        
    except ImportError:
        print("⚠️ Instalando dependencias para Windows...")
        os.system("pip install pywin32 winshell")
        return crear_acceso_directo_windows()
    except Exception as e:
        print(f"❌ Error creando acceso directo: {e}")
        return False

def crear_acceso_directo_linux():
    """Crear acceso directo en Linux"""
    try:
        desktop_dir = Path.home() / "Desktop"
        if not desktop_dir.exists():
            desktop_dir = Path.home() / "Escritorio"
        
        desktop_file = desktop_dir / "GestorSuscripciones.desktop"
        
        content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=Gestor Suscripciones
Comment=Sistema de Gestión de Suscripciones v1.0.0
Exec=python3 "{os.path.join(os.getcwd(), 'main.py')}"
Icon={os.path.join(os.getcwd(), 'icon.png') if os.path.exists('icon.png') else 'applications-office'}
Path={os.getcwd()}
Terminal=false
StartupNotify=true
Categories=Office;Finance;
"""
        
        with open(desktop_file, 'w') as f:
            f.write(content)
        
        # Hacer ejecutable
        os.chmod(desktop_file, 0o755)
        
        print("✅ Acceso directo creado en el Escritorio")
        return True
        
    except Exception as e:
        print(f"❌ Error creando acceso directo: {e}")
        return False

def crear_acceso_directo_macos():
    """Crear acceso directo en macOS"""
    try:
        # Crear script AppleScript
        script_content = f'''
tell application "Finder"
    make alias file to POSIX file "{os.path.join(os.getcwd(), 'main.py')}" at desktop
    set name of result to "Gestor Suscripciones"
end tell
'''
        
        script_file = "/tmp/create_shortcut.scpt"
        with open(script_file, 'w') as f:
            f.write(script_content)
        
        os.system(f"osascript {script_file}")
        os.remove(script_file)
        
        print("✅ Acceso directo creado en el Escritorio")
        return True
        
    except Exception as e:
        print(f"❌ Error creando acceso directo: {e}")
        return False

def crear_script_inicio():
    """Crear script de inicio multiplataforma"""
    sistema = platform.system().lower()
    
    if sistema == "windows":
        # Crear .bat mejorado
        bat_content = f'''@echo off
title Sistema de Gestión de Suscripciones v1.0.0
cd /d "{os.getcwd()}"

echo ========================================
echo   SISTEMA DE GESTIÓN DE SUSCRIPCIONES
echo ========================================
echo Versión: 1.0.0
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no está instalado o no está en PATH
    echo.
    echo Descarga Python desde: https://python.org/downloads/
    echo ⚠️  IMPORTANTE: Marca "Add Python to PATH" durante la instalación
    pause
    exit /b 1
)

REM Verificar dependencias
echo 🔍 Verificando dependencias...
pip show PyQt6 >nul 2>&1
if errorlevel 1 (
    echo 📦 Instalando dependencias...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Error instalando dependencias
        pause
        exit /b 1
    )
)

echo ✅ Dependencias verificadas
echo 🚀 Iniciando sistema...
echo.

python main.py

if errorlevel 1 (
    echo.
    echo ❌ Error al ejecutar el sistema
    echo 📋 Revisa el archivo data/app.log para más detalles
    pause
)
'''
        
        with open("iniciar.bat", 'w', encoding='utf-8') as f:
            f.write(bat_content)
        
        print("✅ Script iniciar.bat actualizado")
        
    else:
        # Crear .sh para Linux/macOS
        sh_content = f'''#!/bin/bash

echo "========================================"
echo "  SISTEMA DE GESTIÓN DE SUSCRIPCIONES"
echo "========================================"
echo "Versión: 1.0.0"
echo ""

cd "{os.getcwd()}"

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 no está instalado"
    echo "Instala Python3 desde tu gestor de paquetes"
    exit 1
fi

# Verificar dependencias
echo "🔍 Verificando dependencias..."
if ! python3 -c "import PyQt6" &> /dev/null; then
    echo "📦 Instalando dependencias..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Error instalando dependencias"
        exit 1
    fi
fi

echo "✅ Dependencias verificadas"
echo "🚀 Iniciando sistema..."
echo ""

python3 main.py

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Error al ejecutar el sistema"
    echo "📋 Revisa el archivo data/app.log para más detalles"
    read -p "Presiona Enter para continuar..."
fi
'''
        
        with open("iniciar.sh", 'w') as f:
            f.write(sh_content)
        
        os.chmod("iniciar.sh", 0o755)
        print("✅ Script iniciar.sh creado")

def main():
    print("🔧 Creando accesos directos y scripts de inicio...")
    print("=" * 50)
    
    sistema = platform.system().lower()
    
    # Crear script de inicio
    crear_script_inicio()
    
    # Crear acceso directo según el sistema
    if sistema == "windows":
        print("\n🖥️ Creando acceso directo para Windows...")
        crear_acceso_directo_windows()
    elif sistema == "linux":
        print("\n🐧 Creando acceso directo para Linux...")
        crear_acceso_directo_linux()
    elif sistema == "darwin":
        print("\n🍎 Creando acceso directo para macOS...")
        crear_acceso_directo_macos()
    else:
        print(f"\n⚠️ Sistema {sistema} no soportado para accesos directos")
    
    print("\n" + "=" * 50)
    print("✅ Configuración completada")
    print("\n📋 FORMAS DE INICIAR EL SISTEMA:")
    
    if sistema == "windows":
        print("1. Doble clic en 'iniciar.bat'")
        print("2. Doble clic en el acceso directo del escritorio")
        print("3. Desde terminal: python main.py")
    else:
        print("1. Ejecutar: ./iniciar.sh")
        print("2. Doble clic en el acceso directo del escritorio")
        print("3. Desde terminal: python3 main.py")
    
    print("\n🔑 CREDENCIALES INICIALES:")
    print("Usuario: admin")
    print("Contraseña: admin123")

if __name__ == "__main__":
    main()
