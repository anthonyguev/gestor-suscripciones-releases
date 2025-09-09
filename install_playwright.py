#!/usr/bin/env python3
"""
Script para instalar Playwright y sus dependencias
"""
import subprocess
import sys
import os

def install_playwright():
    """Instala Playwright y Chromium"""
    try:
        print("🔄 Instalando Playwright...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
        
        print("🔄 Instalando navegadores de Playwright...")
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        
        print("✅ Playwright instalado exitosamente")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error instalando Playwright: {e}")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

def test_installation():
    """Prueba la instalación de Playwright"""
    try:
        from playwright.sync_api import sync_playwright
        print("✅ Playwright importado correctamente")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto("https://www.google.com")
            print("✅ Navegador Chromium funcionando correctamente")
            browser.close()
            
        return True
        
    except ImportError:
        print("❌ No se pudo importar Playwright")
        return False
    except Exception as e:
        print(f"❌ Error probando Playwright: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("INSTALADOR DE PLAYWRIGHT PARA FACTURACIÓN")
    print("=" * 50)
    
    # Verificar si ya está instalado
    try:
        from playwright.sync_api import sync_playwright
        print("ℹ️  Playwright ya está instalado")
        if test_installation():
            print("✅ Todo funciona correctamente")
            sys.exit(0)
    except ImportError:
        pass
    
    # Instalar
    if install_playwright():
        print("\n🧪 Probando instalación...")
        if test_installation():
            print("\n🎉 ¡Instalación completada exitosamente!")
            print("Ahora puede usar la funcionalidad de facturación automática.")
        else:
            print("\n⚠️  Instalación completada pero hay problemas en las pruebas")
    else:
        print("\n❌ Error en la instalación")
        sys.exit(1)
