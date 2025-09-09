#!/bin/bash

echo "📤 Subiendo Release v1.0.0 a GitHub..."
echo "========================================="

# Configurar git
git config --global user.name "anthonyguev"
git config --global user.email "anthonyguev@gmail.com"

# Crear tag
echo "🏷️ Creando tag v1.0.0..."
git tag -a v1.0.0 -m "Release v1.0.0 - Lanzamiento Inicial"

# Subir tag
echo "📤 Subiendo tag a GitHub..."
git push origin v1.0.0

echo ""
echo "✅ Tag creado y subido"
echo ""
echo "🚀 AHORA DEBES:"
echo "1. Ir a: https://github.com/anthonyguev/gestor-suscripciones-releases/releases"
echo "2. Clic en 'Draft a new release'"
echo "3. Seleccionar tag: v1.0.0"
echo "4. Title: Versión 1.0.0 - Lanzamiento Inicial"
echo "5. Subir archivo: dist/GestorSuscripciones_v1.0.0.zip"
echo "6. Description:"
echo ""
cat << 'EOF'
## 🎉 Lanzamiento Inicial v1.0.0

### ✨ Funcionalidades Principales
- ✅ Gestión completa de clientes y suscripciones
- ✅ Control de pagos (pendientes, vencidos, realizados)
- ✅ **Facturación automática con Qobo.pe**
- ✅ Reportes financieros (Balance, Clientes en Mora, Proyecciones)
- ✅ Dashboard ejecutivo con métricas
- ✅ Sistema de actualizaciones automáticas desde GitHub

### 🚀 Instalación
1. Descargar `GestorSuscripciones_v1.0.0.zip`
2. Extraer en una carpeta
3. Instalar Python 3.8+
4. Ejecutar: `pip install -r requirements.txt`
5. Ejecutar: `python main.py` o `iniciar.bat`

### ⚙️ Configuración Inicial
1. Ir a **Configuración → Cuenta Qobo**
2. Ingresar dominio, email y contraseña de Qobo
3. Guardar configuración

### 📋 Requisitos
- Windows 10/11
- Python 3.8 o superior
- Conexión a internet (para Qobo y actualizaciones)

### 🔄 Actualizaciones
El sistema verificará automáticamente nuevas versiones cada 24 horas.

---
**Tamaño:** 476 KB
**Fecha:** 09-09-2025
EOF

echo ""
echo "7. Publish release"
