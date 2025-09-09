#!/bin/bash

echo "📤 Subiendo Release v1.0.1 a GitHub..."
echo "========================================="

# Configurar git
git config --global user.name "anthonyguev"
git config --global user.email "anthonyguev@gmail.com"

# Crear tag v1.0.1
echo "🏷️ Creando tag v1.0.1..."
git tag -a v1.0.1 -m "Release v1.0.1 - Instalación Mejorada"

# Subir tag
echo "📤 Subiendo tag a GitHub..."
git push origin v1.0.1

echo ""
echo "✅ Tag v1.0.1 creado y subido"
echo ""
echo "🚀 AHORA DEBES:"
echo "1. Ir a: https://github.com/anthonyguev/gestor-suscripciones-releases/releases"
echo "2. Clic en 'Draft a new release'"
echo "3. Seleccionar tag: v1.0.1"
echo "4. Title: Versión 1.0.1 - Instalación Mejorada"
echo "5. Subir archivo: dist/GestorSuscripciones_v1.0.1.zip"
echo "6. Description:"
echo ""
cat << 'EOF'
## 🎉 Versión 1.0.1 - Instalación Mejorada

### 🆕 Novedades v1.0.1
- ✅ **Instalación súper fácil**: Solo doble clic en `iniciar.bat`
- ✅ **Script de accesos directos**: Ejecutar `crear_acceso_directo.py`
- ✅ **Guía completa**: Archivo `INSTALACION.md` incluido
- ✅ **Verificación automática**: Scripts verifican Python y dependencias
- ✅ **Mensajes informativos**: Errores claros y soluciones

### ✨ Funcionalidades Principales
- ✅ Gestión completa de clientes y suscripciones
- ✅ Control de pagos (pendientes, vencidos, realizados)
- ✅ **Facturación automática con Qobo.pe**
- ✅ Reportes financieros (Balance, Clientes en Mora, Proyecciones)
- ✅ Dashboard ejecutivo con métricas
- ✅ Sistema de actualizaciones automáticas desde GitHub

### 🚀 Instalación SÚPER FÁCIL
**Windows:**
1. Descargar `GestorSuscripciones_v1.0.1.zip`
2. Extraer en una carpeta
3. **Doble clic en `iniciar.bat`** ¡Y listo!

**Linux/macOS:**
1. Descargar y extraer
2. Ejecutar: `./iniciar.sh`
3. O seguir guía en `INSTALACION.md`

### ⚙️ Configuración Inicial
1. **Login**: admin / admin123
2. Ir a **Configuración → Cuenta Qobo**
3. Ingresar dominio, email y contraseña de Qobo
4. Guardar configuración

### 📋 Requisitos
- Windows 10/11, Linux, macOS
- Python 3.8+ (se instala automáticamente si falta)
- Conexión a internet (para Qobo y actualizaciones)

### 🔄 Actualizaciones
El sistema verificará automáticamente nuevas versiones cada 24 horas.

### 📁 Archivos Incluidos
- `iniciar.bat` - Inicio automático Windows
- `iniciar.sh` - Inicio automático Linux/macOS  
- `crear_acceso_directo.py` - Crear accesos directos
- `INSTALACION.md` - Guía completa de instalación
- `requirements.txt` - Dependencias actualizadas

---
**Tamaño:** 484 KB  
**Fecha:** 09-09-2025  
**Mejoras:** Instalación completamente automatizada
EOF

echo ""
echo "7. Publish release"
echo ""
echo "📦 ARCHIVO LISTO:"
echo "📁 dist/GestorSuscripciones_v1.0.1.zip (484 KB)"
