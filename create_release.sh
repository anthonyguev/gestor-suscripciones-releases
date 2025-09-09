#!/bin/bash

echo "🚀 Creando Release v1.0.1 para Windows..."
echo "========================================="

# Crear directorio de distribución
mkdir -p dist/GestorSuscripciones

# Copiar archivos necesarios
echo "📦 Copiando archivos..."
cp -r config dist/GestorSuscripciones/
cp -r controllers dist/GestorSuscripciones/
cp -r models dist/GestorSuscripciones/
cp -r services dist/GestorSuscripciones/
cp -r views dist/GestorSuscripciones/
cp -r data dist/GestorSuscripciones/
cp main.py dist/GestorSuscripciones/
cp requirements.txt dist/GestorSuscripciones/
cp crear_acceso_directo.py dist/GestorSuscripciones/
cp INSTALACION.md dist/GestorSuscripciones/
cp iniciar.sh dist/GestorSuscripciones/

# Crear README
cat > dist/GestorSuscripciones/README.txt << 'EOF'
========================================
  SISTEMA DE GESTIÓN DE SUSCRIPCIONES
========================================

VERSIÓN: 1.0.1
FECHA: 09-09-2025

INSTALACIÓN SÚPER FÁCIL:
1. Doble clic en "iniciar.bat" (Windows)
2. O ejecutar "python crear_acceso_directo.py" para crear accesos directos
3. Ver INSTALACION.md para guía completa

INSTALACIÓN MANUAL:
1. Instalar Python 3.8 o superior
2. Ejecutar: pip install -r requirements.txt
3. Ejecutar: python main.py

FUNCIONALIDADES:
✅ Gestión de clientes y suscripciones
✅ Control de pagos y facturación
✅ Automatización con Qobo.pe
✅ Reportes financieros
✅ Dashboard ejecutivo
✅ Actualizaciones automáticas desde GitHub

CONFIGURACIÓN INICIAL:
1. Ir a Configuración → Cuenta Qobo
2. Ingresar dominio, email y contraseña
3. Guardar configuración

SOPORTE:
- El sistema verifica actualizaciones automáticamente
- Menú Ayuda → Buscar Actualizaciones

© 2025 - Sistema de Gestión
EOF

# Crear script de inicio para Windows
cat > dist/GestorSuscripciones/iniciar.bat << 'EOF'
@echo off
title Sistema de Gestión de Suscripciones
echo Iniciando Sistema de Gestión...
python main.py
pause
EOF

# Crear script iniciar.bat para Windows
cat > dist/GestorSuscripciones/iniciar.bat << 'EOF'
@echo off
title Sistema de Gestión de Suscripciones v1.0.1
cd /d "%~dp0"

echo ========================================
echo   SISTEMA DE GESTIÓN DE SUSCRIPCIONES
echo ========================================
echo Versión: 1.0.1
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
EOF

# Crear ZIP
echo "📦 Creando archivo ZIP..."
cd dist
zip -r GestorSuscripciones_v1.0.1.zip GestorSuscripciones/

echo ""
echo "✅ Release v1.0.1 creado exitosamente!"
echo "📁 Archivo: dist/GestorSuscripciones_v1.0.1.zip"
echo "📏 Tamaño: $(du -h GestorSuscripciones_v1.0.1.zip | cut -f1)"
echo ""
echo "🚀 Próximos pasos:"
echo "1. Subir a GitHub Releases"
echo "2. Tag: v1.0.1"
