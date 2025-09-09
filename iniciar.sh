#!/bin/bash

echo "========================================"
echo "  SISTEMA DE GESTIÓN DE SUSCRIPCIONES"
echo "========================================"
echo "Versión: 1.0.0"
echo ""

cd "/home/dev1/Proyectos/CONTROL/subscription_manager"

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
