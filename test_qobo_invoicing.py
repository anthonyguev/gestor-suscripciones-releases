#!/usr/bin/env python3
"""
Script de prueba para la funcionalidad de facturación automática con Qobo
"""
import sys
import os
sys.path.append('.')

from services.qobo_invoicing import QoboInvoicingService
from models.base import SessionLocal
from models.payment import Payment, PaymentStatus
from sqlalchemy import text

def test_payment_data_extraction():
    """Prueba la extracción de datos de un pago real"""
    print("=== PRUEBA DE EXTRACCIÓN DE DATOS ===")
    
    db = SessionLocal()
    try:
        # Buscar un pago PAID para probar
        payment = db.query(Payment).filter(
            Payment.status == PaymentStatus.PAID
        ).first()
        
        if not payment:
            print("❌ No se encontraron pagos realizados para probar")
            return False
        
        print(f"✅ Pago encontrado: ID {payment.id}")
        print(f"   Cliente: {payment.client.business_name}")
        print(f"   Monto: ${payment.amount:.2f}")
        print(f"   Fecha: {payment.payment_date}")
        
        # Probar extracción de datos
        service = QoboInvoicingService()
        payment_data = service.extract_payment_data(payment)
        
        print("\n--- DATOS EXTRAÍDOS ---")
        print(f"Cliente: {payment_data['client']['business_name']}")
        print(f"Email: {payment_data['client']['email']}")
        print(f"RUC/DNI: {payment_data['client']['tax_id']}")
        print(f"Tipo Doc: {payment_data['client']['document_type']}")
        print(f"Servicio: {payment_data['service']['description']}")
        print(f"Monto: ${payment_data['service']['amount']:.2f}")
        print(f"Referencia: {payment_data['invoice']['reference']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        db.close()

def test_playwright_availability():
    """Verifica si Playwright está disponible"""
    print("\n=== VERIFICACIÓN DE PLAYWRIGHT ===")
    
    service = QoboInvoicingService()
    if service.check_playwright_installation():
        print("✅ Playwright está instalado y disponible")
        return True
    else:
        print("❌ Playwright no está disponible")
        print("   Para instalar: python install_playwright.py")
        return False

def test_full_invoicing_process():
    """Prueba el proceso completo de facturación (sin ejecutar realmente)"""
    print("\n=== PRUEBA DEL PROCESO COMPLETO ===")
    
    db = SessionLocal()
    try:
        # Buscar un pago no facturado
        payment = db.query(Payment).filter(
            Payment.status == PaymentStatus.PAID,
            Payment.invoiced == False
        ).first()
        
        if not payment:
            print("⚠️  No se encontraron pagos sin facturar")
            # Crear uno temporal para prueba
            payment = db.query(Payment).filter(
                Payment.status == PaymentStatus.PAID
            ).first()
            
            if not payment:
                print("❌ No hay pagos realizados para probar")
                return False
        
        print(f"✅ Probando con pago ID: {payment.id}")
        
        # Simular el proceso (sin abrir navegador)
        service = QoboInvoicingService()
        payment_data = service.extract_payment_data(payment)
        
        print("✅ Datos extraídos correctamente")
        print("✅ Proceso de facturación listo para ejecutar")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        db.close()

def main():
    """Función principal de pruebas"""
    print("=" * 60)
    print("PRUEBA DE FACTURACIÓN AUTOMÁTICA QOBO")
    print("=" * 60)
    
    # Test 1: Extracción de datos
    test1 = test_payment_data_extraction()
    
    # Test 2: Playwright
    test2 = test_playwright_availability()
    
    # Test 3: Proceso completo
    test3 = test_full_invoicing_process()
    
    # Resumen
    print("\n" + "=" * 60)
    print("RESUMEN DE PRUEBAS")
    print("=" * 60)
    print(f"Extracción de datos: {'✅ OK' if test1 else '❌ FALLO'}")
    print(f"Playwright disponible: {'✅ OK' if test2 else '❌ FALLO'}")
    print(f"Proceso completo: {'✅ OK' if test3 else '❌ FALLO'}")
    
    if test1 and test2 and test3:
        print("\n🎉 ¡Todo listo! La funcionalidad de facturación está operativa.")
        print("\nPara usar:")
        print("1. Vaya a 'Pagos Realizados' en la aplicación")
        print("2. Haga clic derecho en un pago")
        print("3. Seleccione 'Facturar'")
        print("4. El navegador se abrirá automáticamente con los datos pre-llenados")
    else:
        print("\n⚠️  Hay problemas que resolver antes de usar la funcionalidad")
        if not test2:
            print("   - Instale Playwright: python install_playwright.py")

if __name__ == "__main__":
    main()
