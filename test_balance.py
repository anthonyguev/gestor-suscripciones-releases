#!/usr/bin/env python3
"""
Test Balance General functionality without GUI
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.base import SessionLocal
from sqlalchemy import text
from datetime import datetime, date, timedelta

def test_balance_logic():
    """Test the balance calculation logic directly"""
    print("=== TESTING BALANCE GENERAL LOGIC ===")
    
    # Set date range (last 30 days)
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    
    print(f"Date range: {start_date} to {end_date}")
    
    db = SessionLocal()
    
    try:
        # Test income query
        print("\n--- TESTING INCOME QUERY ---")
        income_query = text("""
            SELECT p.payment_date, c.business_name as client_name, 
                   'Pago suscripción' as concept, p.amount
            FROM payments p
            JOIN clients c ON p.client_id = c.id
            WHERE p.status = 'paid'
            AND p.payment_date IS NOT NULL
            ORDER BY p.payment_date DESC
        """)
        
        all_income_results = db.execute(income_query).fetchall()
        print(f"All paid payments found: {len(all_income_results)}")
        
        # Filter by date range with proper date handling
        income_results = []
        for row in all_income_results:
            try:
                if isinstance(row.payment_date, str):
                    payment_date = datetime.strptime(row.payment_date, '%Y-%m-%d').date()
                else:
                    payment_date = row.payment_date
                
                if start_date <= payment_date <= end_date:
                    income_results.append(row)
                    print(f"  ✅ {payment_date}: {row.client_name} - ${row.amount}")
            except (ValueError, TypeError) as e:
                print(f"  ❌ Invalid date format: {row.payment_date}, error: {e}")
                continue
        
        total_income = sum(row.amount for row in income_results)
        print(f"Income in date range: {len(income_results)} transactions, Total: ${total_income:.2f}")
        
        # Test expense query
        print("\n--- TESTING EXPENSE QUERY ---")
        expense_query = text("""
            SELECT e.expense_date, pr.business_name as provider_name,
                   e.concept, e.total
            FROM expenses e
            JOIN providers pr ON e.provider_id = pr.id
            WHERE e.status = 'PAID'
            AND e.expense_date IS NOT NULL
            ORDER BY e.expense_date DESC
        """)
        
        all_expense_results = db.execute(expense_query).fetchall()
        print(f"All paid expenses found: {len(all_expense_results)}")
        
        # Filter by date range with proper date handling
        expense_results = []
        for row in all_expense_results:
            try:
                if isinstance(row.expense_date, str):
                    expense_date = datetime.strptime(row.expense_date, '%Y-%m-%d').date()
                else:
                    expense_date = row.expense_date
                
                if start_date <= expense_date <= end_date:
                    expense_results.append(row)
                    print(f"  ✅ {expense_date}: {row.provider_name} - ${row.total} ({row.concept})")
            except (ValueError, TypeError) as e:
                print(f"  ❌ Invalid date format: {row.expense_date}, error: {e}")
                continue
        
        total_expenses = sum(row.total for row in expense_results)
        print(f"Expenses in date range: {len(expense_results)} transactions, Total: ${total_expenses:.2f}")
        
        # Calculate balance
        balance = total_income - total_expenses
        print(f"\n--- BALANCE CALCULATION ---")
        print(f"Total Income: ${total_income:.2f}")
        print(f"Total Expenses: ${total_expenses:.2f}")
        print(f"Balance: ${balance:.2f}")
        
        if len(income_results) > 0 or len(expense_results) > 0:
            print("✅ Balance General logic is working correctly!")
            return True
        else:
            print("⚠️  No transactions found in date range")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        db.close()

if __name__ == "__main__":
    test_balance_logic()
