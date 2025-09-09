# 📦 GUÍA DE INSTALACIÓN - Sistema de Gestión de Suscripciones v1.0.0

## 🖥️ **REQUISITOS DEL SISTEMA**
- **Sistema Operativo**: Windows 10/11, Linux Ubuntu 18+, macOS 10.14+
- **Python**: Versión 3.8 o superior
- **RAM**: Mínimo 4GB (recomendado 8GB)
- **Espacio**: 500MB libres
- **Internet**: Para facturación Qobo y actualizaciones

---

## 🚀 **INSTALACIÓN EN WINDOWS**

### **Método 1: Instalación Automática (Recomendado)**
1. **Descargar** el archivo `GestorSuscripciones_v1.0.0.zip`
2. **Extraer** en una carpeta (ej: `C:\GestorSuscripciones\`)
3. **Doble clic** en `iniciar.bat`
4. El sistema instalará automáticamente las dependencias

### **Método 2: Instalación Manual**
1. **Instalar Python**:
   - Descargar desde: https://python.org/downloads/
   - ✅ Marcar "Add Python to PATH"
   - Instalar con configuración por defecto

2. **Descargar y extraer** el sistema:
   ```
   GestorSuscripciones_v1.0.0.zip → C:\GestorSuscripciones\
   ```

3. **Abrir terminal** (cmd o PowerShell):
   ```cmd
   cd C:\GestorSuscripciones\
   pip install -r requirements.txt
   python main.py
   ```

---

## 🐧 **INSTALACIÓN EN LINUX**

### **Ubuntu/Debian:**
```bash
# 1. Actualizar sistema
sudo apt update && sudo apt upgrade -y

# 2. Instalar Python y pip
sudo apt install python3 python3-pip python3-venv -y

# 3. Descargar y extraer
wget https://github.com/anthonyguev/gestor-suscripciones-releases/releases/download/v1.0.0/GestorSuscripciones_v1.0.0.zip
unzip GestorSuscripciones_v1.0.0.zip
cd GestorSuscripciones/

# 4. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# 5. Instalar dependencias
pip install -r requirements.txt

# 6. Ejecutar
python main.py
```

### **CentOS/RHEL/Fedora:**
```bash
# 1. Instalar Python
sudo dnf install python3 python3-pip -y  # Fedora
# sudo yum install python3 python3-pip -y  # CentOS/RHEL

# 2-6. Seguir pasos 3-6 de Ubuntu
```

---

## 🍎 **INSTALACIÓN EN macOS**

### **Con Homebrew (Recomendado):**
```bash
# 1. Instalar Homebrew (si no está instalado)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Instalar Python
brew install python

# 3. Descargar y extraer
curl -L -o GestorSuscripciones_v1.0.0.zip https://github.com/anthonyguev/gestor-suscripciones-releases/releases/download/v1.0.0/GestorSuscripciones_v1.0.0.zip
unzip GestorSuscripciones_v1.0.0.zip
cd GestorSuscripciones/

# 4. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# 5. Instalar dependencias
pip install -r requirements.txt

# 6. Ejecutar
python main.py
```

---

## ⚙️ **CONFIGURACIÓN INICIAL**

### **1. Primer Inicio**
- **Usuario**: `admin`
- **Contraseña**: `admin123`

### **2. Configurar Qobo (Obligatorio para facturación)**
1. Ir a **⚙️ Configuración** → **🌐 Cuenta Qobo**
2. Llenar campos:
   - **Dominio**: `empresa` (si tu URL es empresa.qobo.pe)
   - **Email**: tu-email@ejemplo.com
   - **Contraseña**: tu-contraseña-qobo
3. **🔍 Probar Conexión**
4. **💾 Guardar Configuración**

### **3. Verificar Funcionamiento**
1. Crear un cliente de prueba
2. Crear un plan básico
3. Generar una suscripción
4. Probar facturación automática

---

## 🔧 **DEPENDENCIAS PRINCIPALES**
```txt
PyQt6>=6.4.0          # Interfaz gráfica
SQLAlchemy>=1.4.0     # Base de datos
requests>=2.28.0      # Conexiones HTTP
openpyxl>=3.0.0       # Exportar Excel
matplotlib>=3.5.0     # Gráficos
playwright>=1.30.0    # Automatización web
```

---

## 🚨 **SOLUCIÓN DE PROBLEMAS**

### **Error: "Python no reconocido"**
- **Windows**: Reinstalar Python marcando "Add to PATH"
- **Linux/macOS**: Usar `python3` en lugar de `python`

### **Error: "No module named 'PyQt6'"**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### **Error: "Permission denied"**
- **Linux/macOS**: Usar `sudo` o cambiar permisos
- **Windows**: Ejecutar como Administrador

### **Error de conexión Qobo**
1. Verificar credenciales en Configuración
2. Probar conexión a internet
3. Verificar que el dominio Qobo sea correcto

---

## 📞 **SOPORTE**

### **Actualizaciones Automáticas**
- El sistema verifica actualizaciones cada 24 horas
- **Menú**: Ayuda → Buscar Actualizaciones

### **Logs del Sistema**
- **Ubicación**: `data/app.log`
- Contiene información de errores y funcionamiento

### **Respaldos**
- **Automáticos**: Cada inicio del sistema
- **Ubicación**: `backups/`
- **Formato**: `backup_YYYYMMDD_HHMMSS.db`

---

## 🎯 **INICIO RÁPIDO**

1. **Descargar** → **Extraer** → **Ejecutar `iniciar.bat`** (Windows)
2. **Login**: admin / admin123
3. **Configurar Qobo** en Configuración
4. **Crear cliente** → **Crear plan** → **Crear suscripción**
5. **¡Listo para facturar!** 🎉

---

**Versión**: 1.0.0  
**Fecha**: 09-09-2025  
**Soporte**: Sistema de actualizaciones automáticas integrado
