#!/usr/bin/env python3
"""
Debug script for Balance General data issues
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.base import SessionLocal, init_db
from sqlalchemy import text
from datetime import datetime, timedelta

def debug_balance_data():
    """Debug balance general data"""
    print("=== DEBUGGING BALANCE GENERAL DATA ===")
    
    # Initialize database
    try:
        init_db()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return
    
    db = SessionLocal()
    
    try:
        # Check payments table
        print("\n--- PAYMENTS TABLE ---")
        payments_count = db.execute(text("SELECT COUNT(*) as count FROM payments")).fetchone().count
        print(f"Total payments: {payments_count}")
        
        if payments_count > 0:
            # Check payment statuses
            status_query = text("""
                SELECT status, COUNT(*) as count 
                FROM payments 
                GROUP BY status
            """)
            statuses = db.execute(status_query).fetchall()
            for status in statuses:
                print(f"  - {status.status}: {status.count}")
            
            # Check paid payments with dates
            paid_query = text("""
                SELECT p.id, p.payment_date, p.amount, p.status, c.business_name
                FROM payments p
                LEFT JOIN clients c ON p.client_id = c.id
                WHERE p.status = 'paid'
                ORDER BY p.payment_date DESC
                LIMIT 10
            """)
            paid_payments = db.execute(paid_query).fetchall()
            print(f"\nPaid payments found: {len(paid_payments)}")
            for payment in paid_payments:
                print(f"  - ID: {payment.id}, Date: {payment.payment_date}, Amount: {payment.amount}, Client: {payment.business_name}")
        
        # Check expenses table
        print("\n--- EXPENSES TABLE ---")
        expenses_count = db.execute(text("SELECT COUNT(*) as count FROM expenses")).fetchone().count
        print(f"Total expenses: {expenses_count}")
        
        if expenses_count > 0:
            # Check expense statuses
            expense_status_query = text("""
                SELECT status, COUNT(*) as count 
                FROM expenses 
                GROUP BY status
            """)
            expense_statuses = db.execute(expense_status_query).fetchall()
            for status in expense_statuses:
                print(f"  - {status.status}: {status.count}")
            
            # Check paid expenses with dates
            paid_expense_query = text("""
                SELECT e.id, e.expense_date, e.total, e.status, e.concept, pr.business_name
                FROM expenses e
                LEFT JOIN providers pr ON e.provider_id = pr.id
                WHERE e.status = 'paid'
                ORDER BY e.expense_date DESC
                LIMIT 10
            """)
            paid_expenses = db.execute(paid_expense_query).fetchall()
            print(f"\nPaid expenses found: {len(paid_expenses)}")
            for expense in paid_expenses:
                print(f"  - ID: {expense.id}, Date: {expense.expense_date}, Amount: {expense.total}, Provider: {expense.business_name}, Concept: {expense.concept}")
        
        # Check clients table
        print("\n--- CLIENTS TABLE ---")
        clients_count = db.execute(text("SELECT COUNT(*) as count FROM clients")).fetchone().count
        print(f"Total clients: {clients_count}")
        
        # Check providers table
        print("\n--- PROVIDERS TABLE ---")
        providers_count = db.execute(text("SELECT COUNT(*) as count FROM providers")).fetchone().count
        print(f"Total providers: {providers_count}")
        
        # Test the exact query from balance_report.py
        print("\n--- TESTING BALANCE REPORT QUERIES ---")
        
        # Test date range (last 30 days)
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=30)
        print(f"Date range: {start_date} to {end_date}")
        
        # Test income query
        income_query = text("""
            SELECT p.payment_date, c.business_name as client_name, 
                   'Pago suscripción' as concept, p.amount
            FROM payments p
            JOIN clients c ON p.client_id = c.id
            WHERE p.status = 'paid'
            AND p.payment_date IS NOT NULL
            AND p.payment_date BETWEEN :start_date AND :end_date
            ORDER BY p.payment_date DESC
        """)
        
        income_results = db.execute(income_query, {
            'start_date': start_date,
            'end_date': end_date
        }).fetchall()
        
        print(f"Income results in date range: {len(income_results)}")
        total_income = sum(row.amount for row in income_results)
        print(f"Total income: {total_income}")
        
        # Test expense query
        expense_query = text("""
            SELECT e.expense_date, pr.business_name as provider_name,
                   e.concept, e.total
            FROM expenses e
            JOIN providers pr ON e.provider_id = pr.id
            WHERE e.status = 'paid'
            AND e.expense_date IS NOT NULL
            AND e.expense_date BETWEEN :start_date AND :end_date
            ORDER BY e.expense_date DESC
        """)
        
        expense_results = db.execute(expense_query, {
            'start_date': start_date,
            'end_date': end_date
        }).fetchall()
        
        print(f"Expense results in date range: {len(expense_results)}")
        total_expenses = sum(row.total for row in expense_results)
        print(f"Total expenses: {total_expenses}")
        
        balance = total_income - total_expenses
        print(f"Balance: {balance}")
        
        # If no data in date range, try wider range
        if len(income_results) == 0 and len(expense_results) == 0:
            print("\n--- TRYING WIDER DATE RANGE (6 months) ---")
            wider_start = end_date - timedelta(days=180)
            
            wider_income = db.execute(income_query, {
                'start_date': wider_start,
                'end_date': end_date
            }).fetchall()
            
            wider_expenses = db.execute(expense_query, {
                'start_date': wider_start,
                'end_date': end_date
            }).fetchall()
            
            print(f"Income in 6 months: {len(wider_income)}")
            print(f"Expenses in 6 months: {len(wider_expenses)}")
        
    except Exception as e:
        print(f"❌ Error during debug: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()
    
    print("\n=== DEBUG COMPLETE ===")

if __name__ == "__main__":
    debug_balance_data()
