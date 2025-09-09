#!/usr/bin/env python3
"""
Script to diagnose payment inconsistency for client Troy
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.base import SessionLocal, init_db
from models.client import Client
from models.payment import Payment, PaymentStatus
from models.subscription import Subscription
from datetime import date, datetime

def diagnose_troy_payments():
    """Diagnose payment inconsistency for Troy"""
    print("🔍 DIAGNÓSTICO DE INCONSISTENCIA DE PAGOS - CLIENTE TROY")
    print("=" * 60)
    
    init_db()
    db = SessionLocal()
    
    try:
        # Find Troy client
        troy = db.query(Client).filter(Client.business_name.ilike('%troy%')).first()
        if not troy:
            print("❌ Cliente Troy no encontrado")
            return
        
        print(f"👤 Cliente encontrado: {troy.business_name} (ID: {troy.id})")
        
        # Get Troy's subscriptions
        subscriptions = db.query(Subscription).filter(Subscription.client_id == troy.id).all()
        print(f"📋 Suscripciones: {len(subscriptions)}")
        
        for sub in subscriptions:
            print(f"   - Suscripción #{sub.id}: {sub.plan.name}")
            print(f"     Período: {sub.start_date} - {sub.end_date}")
            print(f"     Estado: {sub.status.value}")
            print(f"     Auto-renovación: {sub.auto_renew}")
        
        # Get all payments for Troy
        payments = db.query(Payment).filter(Payment.client_id == troy.id).all()
        print(f"\n💰 PAGOS ENCONTRADOS: {len(payments)}")
        
        for payment in payments:
            print(f"\n   📄 Pago #{payment.id}:")
            print(f"      Monto: S/ {payment.amount}")
            print(f"      Fecha vencimiento: {payment.due_date}")
            print(f"      Estado: {payment.status.value}")
            print(f"      Fecha pago: {payment.payment_date}")
            print(f"      Método: {payment.payment_method}")
            print(f"      Referencia: {payment.reference}")
            print(f"      Suscripción: #{payment.subscription_id}")
            print(f"      Notas: {payment.notes}")
            
            # Check for inconsistencies
            if payment.status == PaymentStatus.PAID and not payment.payment_date:
                print(f"      ⚠️  INCONSISTENCIA: Estado PAID pero sin fecha de pago")
            
            if payment.status == PaymentStatus.PENDING and payment.payment_date:
                print(f"      ⚠️  INCONSISTENCIA: Estado PENDING pero con fecha de pago")
            
            if payment.status == PaymentStatus.PAID and not payment.payment_method:
                print(f"      ⚠️  INCONSISTENCIA: Estado PAID pero sin método de pago")
        
        # Check for duplicate payments
        print(f"\n🔍 VERIFICACIÓN DE DUPLICADOS:")
        seen_payments = {}
        for payment in payments:
            key = (payment.subscription_id, payment.due_date, payment.amount)
            if key in seen_payments:
                print(f"   ⚠️  POSIBLE DUPLICADO:")
                print(f"      Pago #{seen_payments[key].id} vs Pago #{payment.id}")
                print(f"      Misma suscripción, fecha y monto")
            else:
                seen_payments[key] = payment
        
        # Check payment status transitions
        print(f"\n📊 ANÁLISIS DE ESTADOS:")
        pending_count = sum(1 for p in payments if p.status == PaymentStatus.PENDING)
        paid_count = sum(1 for p in payments if p.status == PaymentStatus.PAID)
        overdue_count = sum(1 for p in payments if p.status == PaymentStatus.OVERDUE)
        
        print(f"   Pendientes: {pending_count}")
        print(f"   Pagados: {paid_count}")
        print(f"   Vencidos: {overdue_count}")
        
        # Check recent payment activity
        print(f"\n⏰ ACTIVIDAD RECIENTE:")
        today = date.today()
        recent_payments = [p for p in payments if p.due_date >= today or 
                          (p.payment_date and p.payment_date >= today)]
        
        for payment in recent_payments:
            print(f"   📅 Pago #{payment.id}: {payment.status.value} - Vence: {payment.due_date}")
        
        print(f"\n🎯 RECOMENDACIONES:")
        print("1. Verificar que todos los pagos PAID tengan fecha y método de pago")
        print("2. Revisar pagos PENDING que puedan tener información de pago")
        print("3. Eliminar posibles duplicados")
        print("4. Sincronizar estados con la información real")
        
    except Exception as e:
        print(f"❌ Error durante diagnóstico: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    diagnose_troy_payments()
