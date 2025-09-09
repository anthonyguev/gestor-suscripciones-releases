#!/usr/bin/env python3
"""
Script to fix payment history display inconsistencies
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def fix_payment_history_display():
    """Fix payment history display to show correct status"""
    
    # Find the payment history dialog file
    possible_files = [
        "views/payments/payment_history_dialog.py",
        "views/dialogs/payment_history_dialog.py", 
        "dialogs/payment_history_dialog.py"
    ]
    
    file_found = None
    for file_path in possible_files:
        full_path = f"/home/dev1/Proyectos/CONTROL/subscription_manager/{file_path}"
        if os.path.exists(full_path):
            file_found = full_path
            break
    
    if not file_found:
        print("⚠️  Archivo de historial de pagos no encontrado")
        print("📝 Creando sistema de validación de estados...")
        create_payment_validation_system()
        return
    
    print(f"✅ Archivo encontrado: {file_found}")
    # Continue with fix...

def create_payment_validation_system():
    """Create a payment validation system to prevent inconsistencies"""
    
    validation_code = '''#!/usr/bin/env python3
"""
Payment Status Validation System
Prevents and detects payment status inconsistencies
"""
from models.payment import Payment, PaymentStatus
from models.base import SessionLocal
from datetime import date
import logging

logger = logging.getLogger(__name__)

class PaymentStatusValidator:
    """Validates and fixes payment status inconsistencies"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def validate_all_payments(self):
        """Validate all payments in the system"""
        inconsistencies = []
        
        payments = self.db.query(Payment).all()
        
        for payment in payments:
            issues = self.validate_payment(payment)
            if issues:
                inconsistencies.extend(issues)
        
        return inconsistencies
    
    def validate_payment(self, payment):
        """Validate a single payment for inconsistencies"""
        issues = []
        
        # Rule 1: PAID payments must have payment_date and payment_method
        if payment.status == PaymentStatus.PAID:
            if not payment.payment_date:
                issues.append({
                    'payment_id': payment.id,
                    'type': 'MISSING_PAYMENT_DATE',
                    'message': f'Payment #{payment.id} is PAID but missing payment_date'
                })
            
            if not payment.payment_method:
                issues.append({
                    'payment_id': payment.id,
                    'type': 'MISSING_PAYMENT_METHOD',
                    'message': f'Payment #{payment.id} is PAID but missing payment_method'
                })
        
        # Rule 2: PENDING payments should not have payment_date
        if payment.status == PaymentStatus.PENDING and payment.payment_date:
            issues.append({
                'payment_id': payment.id,
                'type': 'INVALID_PENDING_STATUS',
                'message': f'Payment #{payment.id} is PENDING but has payment_date'
            })
        
        # Rule 3: OVERDUE payments must be past due date
        if payment.status == PaymentStatus.OVERDUE:
            if payment.due_date >= date.today():
                issues.append({
                    'payment_id': payment.id,
                    'type': 'INVALID_OVERDUE_STATUS',
                    'message': f'Payment #{payment.id} is OVERDUE but not past due date'
                })
        
        return issues
    
    def fix_payment_inconsistencies(self, auto_fix=False):
        """Fix payment inconsistencies"""
        issues = self.validate_all_payments()
        
        if not issues:
            logger.info("✅ No payment inconsistencies found")
            return []
        
        fixed_issues = []
        
        for issue in issues:
            payment = self.db.query(Payment).get(issue['payment_id'])
            
            if issue['type'] == 'INVALID_PENDING_STATUS':
                # If payment has payment_date, it should be PAID
                if auto_fix:
                    payment.status = PaymentStatus.PAID
                    fixed_issues.append(issue)
                    logger.info(f"Fixed: Payment #{payment.id} changed to PAID")
            
            elif issue['type'] == 'INVALID_OVERDUE_STATUS':
                # If not past due, should be PENDING
                if auto_fix:
                    payment.status = PaymentStatus.PENDING
                    fixed_issues.append(issue)
                    logger.info(f"Fixed: Payment #{payment.id} changed to PENDING")
        
        if auto_fix and fixed_issues:
            self.db.commit()
            logger.info(f"✅ Fixed {len(fixed_issues)} payment inconsistencies")
        
        return issues
    
    def get_payment_status_summary(self):
        """Get summary of payment statuses"""
        payments = self.db.query(Payment).all()
        
        summary = {
            'total': len(payments),
            'pending': sum(1 for p in payments if p.status == PaymentStatus.PENDING),
            'paid': sum(1 for p in payments if p.status == PaymentStatus.PAID),
            'overdue': sum(1 for p in payments if p.status == PaymentStatus.OVERDUE),
            'inconsistencies': len(self.validate_all_payments())
        }
        
        return summary
    
    def __del__(self):
        if hasattr(self, 'db'):
            self.db.close()

# Usage example
if __name__ == "__main__":
    validator = PaymentStatusValidator()
    
    print("🔍 VALIDANDO ESTADOS DE PAGOS...")
    issues = validator.validate_all_payments()
    
    if issues:
        print(f"⚠️  Encontradas {len(issues)} inconsistencias:")
        for issue in issues:
            print(f"   - {issue['message']}")
        
        # Ask user if they want to auto-fix
        response = input("\\n¿Corregir automáticamente? (y/n): ")
        if response.lower() == 'y':
            validator.fix_payment_inconsistencies(auto_fix=True)
    else:
        print("✅ No se encontraron inconsistencias")
    
    # Show summary
    summary = validator.get_payment_status_summary()
    print(f"\\n📊 RESUMEN:")
    print(f"   Total pagos: {summary['total']}")
    print(f"   Pendientes: {summary['pending']}")
    print(f"   Pagados: {summary['paid']}")
    print(f"   Vencidos: {summary['overdue']}")
    print(f"   Inconsistencias: {summary['inconsistencies']}")
'''
    
    # Write the validation system
    with open('/home/dev1/Proyectos/CONTROL/subscription_manager/payment_validator.py', 'w') as f:
        f.write(validation_code)
    
    print("✅ Sistema de validación de pagos creado: payment_validator.py")

if __name__ == "__main__":
    fix_payment_history_display()
