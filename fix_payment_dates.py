#!/usr/bin/env python3
"""
Fix payment dates for Balance General
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.base import SessionLocal, init_db
from sqlalchemy import text
from datetime import datetime, timedelta, date

def fix_payment_dates():
    """Fix NULL payment dates for paid payments"""
    print("=== FIXING PAYMENT DATES ===")
    
    db = SessionLocal()
    
    try:
        # Find paid payments with NULL payment_date
        null_dates_query = text("""
            SELECT id, status, created_at, due_date
            FROM payments 
            WHERE status = 'paid' AND payment_date IS NULL
        """)
        
        payments_to_fix = db.execute(null_dates_query).fetchall()
        print(f"Found {len(payments_to_fix)} paid payments with NULL payment_date")
        
        for payment in payments_to_fix:
            # Use due_date or created_at as payment_date
            payment_date = payment.due_date or payment.created_at.date()
            
            update_query = text("""
                UPDATE payments 
                SET payment_date = :payment_date 
                WHERE id = :payment_id
            """)
            
            db.execute(update_query, {
                'payment_date': payment_date,
                'payment_id': payment.id
            })
            
            print(f"  - Updated payment ID {payment.id} with date {payment_date}")
        
        # Also fix expenses if needed
        null_expense_dates_query = text("""
            SELECT id, status, created_at
            FROM expenses 
            WHERE status = 'paid' AND expense_date IS NULL
        """)
        
        expenses_to_fix = db.execute(null_expense_dates_query).fetchall()
        print(f"Found {len(expenses_to_fix)} paid expenses with NULL expense_date")
        
        for expense in expenses_to_fix:
            expense_date = expense.created_at.date()
            
            update_expense_query = text("""
                UPDATE expenses 
                SET expense_date = :expense_date 
                WHERE id = :expense_id
            """)
            
            db.execute(update_expense_query, {
                'expense_date': expense_date,
                'expense_id': expense.id
            })
            
            print(f"  - Updated expense ID {expense.id} with date {expense_date}")
        
        # Commit changes
        db.commit()
        print("✅ All changes committed successfully")
        
        # Verify the fix
        print("\n--- VERIFICATION ---")
        
        # Check payments again
        paid_with_dates = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM payments 
            WHERE status = 'paid' AND payment_date IS NOT NULL
        """)).fetchone().count
        
        print(f"Paid payments with valid dates: {paid_with_dates}")
        
        # Check expenses again  
        paid_expenses_with_dates = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM expenses 
            WHERE status = 'paid' AND expense_date IS NOT NULL
        """)).fetchone().count
        
        print(f"Paid expenses with valid dates: {paid_expenses_with_dates}")
        
        # Test balance calculation
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=30)
        
        income_query = text("""
            SELECT SUM(p.amount) as total_income
            FROM payments p
            WHERE p.status = 'paid'
            AND p.payment_date IS NOT NULL
            AND p.payment_date BETWEEN :start_date AND :end_date
        """)
        
        income_result = db.execute(income_query, {
            'start_date': start_date,
            'end_date': end_date
        }).fetchone()
        
        total_income = income_result.total_income or 0
        print(f"Total income in last 30 days: {total_income}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()
    
    print("\n=== FIX COMPLETE ===")

if __name__ == "__main__":
    fix_payment_dates()
