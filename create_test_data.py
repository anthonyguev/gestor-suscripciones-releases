#!/usr/bin/env python3
"""
Create test data for Balance General
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.base import SessionLocal, init_db
from sqlalchemy import text
from datetime import datetime, timedelta, date
import random

def create_test_data():
    """Create test payments and expenses with valid dates"""
    print("=== CREATING TEST DATA FOR BALANCE GENERAL ===")
    
    db = SessionLocal()
    
    try:
        # First, let's see what we have
        print("\n--- CURRENT DATA ---")
        
        # Check existing payments
        payments_query = text("""
            SELECT p.id, p.status, p.payment_date, p.amount, c.business_name
            FROM payments p
            LEFT JOIN clients c ON p.client_id = c.id
            ORDER BY p.id
        """)
        
        existing_payments = db.execute(payments_query).fetchall()
        print(f"Existing payments: {len(existing_payments)}")
        for payment in existing_payments:
            print(f"  - ID: {payment.id}, Status: {payment.status}, Date: {payment.payment_date}, Amount: {payment.amount}, Client: {payment.business_name}")
        
        # Get client IDs
        clients_query = text("SELECT id, business_name FROM clients")
        clients = db.execute(clients_query).fetchall()
        print(f"\nAvailable clients: {len(clients)}")
        for client in clients:
            print(f"  - ID: {client.id}, Name: {client.business_name}")
        
        if not clients:
            print("❌ No clients found. Cannot create test payments.")
            return
        
        # Update existing PAID payments to have valid dates
        print("\n--- UPDATING EXISTING PAID PAYMENTS ---")
        
        update_paid_query = text("""
            UPDATE payments 
            SET payment_date = date('now', '-' || (id * 5) || ' days')
            WHERE status = 'paid' AND payment_date IS NULL
        """)
        
        result = db.execute(update_paid_query)
        print(f"Updated {result.rowcount} existing paid payments with dates")
        
        # Create some additional test payments
        print("\n--- CREATING ADDITIONAL TEST PAYMENTS ---")
        
        # Create payments for the last 30 days
        for i in range(5):
            days_ago = random.randint(1, 30)
            payment_date = date.today() - timedelta(days=days_ago)
            amount = random.uniform(50, 500)
            client_id = random.choice(clients).id
            
            insert_payment_query = text("""
                INSERT INTO payments (
                    client_id, subscription_id, amount, payment_date, 
                    due_date, status, created_at, updated_at
                ) VALUES (
                    :client_id, 1, :amount, :payment_date, 
                    :payment_date, 'paid', datetime('now'), datetime('now')
                )
            """)
            
            db.execute(insert_payment_query, {
                'client_id': client_id,
                'amount': amount,
                'payment_date': payment_date
            })
            
            print(f"  - Created payment: ${amount:.2f} on {payment_date}")
        
        # Check providers for expenses
        providers_query = text("SELECT id, business_name FROM providers")
        providers = db.execute(providers_query).fetchall()
        print(f"\nAvailable providers: {len(providers)}")
        
        if providers:
            print("\n--- CREATING TEST EXPENSES ---")
            
            # Create some test expenses
            for i in range(3):
                days_ago = random.randint(1, 30)
                expense_date = date.today() - timedelta(days=days_ago)
                total = random.uniform(20, 200)
                provider_id = random.choice(providers).id
                
                insert_expense_query = text("""
                    INSERT INTO expenses (
                        provider_id, expense_date, concept, subtotal, 
                        total, status, created_at, updated_at
                    ) VALUES (
                        :provider_id, :expense_date, :concept, :subtotal,
                        :total, 'PAID', datetime('now'), datetime('now')
                    )
                """)
                
                db.execute(insert_expense_query, {
                    'provider_id': provider_id,
                    'expense_date': expense_date,
                    'concept': f'Gasto de prueba {i+1}',
                    'subtotal': total * 0.85,  # Assuming some tax
                    'total': total
                })
                
                print(f"  - Created expense: ${total:.2f} on {expense_date}")
        
        # Commit all changes
        db.commit()
        print("✅ All test data created successfully")
        
        # Verify the results
        print("\n--- VERIFICATION ---")
        
        # Test the balance calculation
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        # Income verification
        income_query = text("""
            SELECT p.payment_date, c.business_name, p.amount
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
        
        total_income = sum(row.amount for row in income_results)
        print(f"Income transactions found: {len(income_results)}")
        print(f"Total income: ${total_income:.2f}")
        
        for row in income_results:
            print(f"  - {row.payment_date}: {row.business_name} - ${row.amount:.2f}")
        
        # Expense verification
        expense_query = text("""
            SELECT e.expense_date, pr.business_name, e.total, e.concept
            FROM expenses e
            JOIN providers pr ON e.provider_id = pr.id
            WHERE e.status = 'PAID'
            AND e.expense_date IS NOT NULL
            AND e.expense_date BETWEEN :start_date AND :end_date
            ORDER BY e.expense_date DESC
        """)
        
        expense_results = db.execute(expense_query, {
            'start_date': start_date,
            'end_date': end_date
        }).fetchall()
        
        total_expenses = sum(row.total for row in expense_results)
        print(f"\nExpense transactions found: {len(expense_results)}")
        print(f"Total expenses: ${total_expenses:.2f}")
        
        for row in expense_results:
            print(f"  - {row.expense_date}: {row.business_name} - ${row.total:.2f} ({row.concept})")
        
        balance = total_income - total_expenses
        print(f"\nBalance: ${balance:.2f}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()
    
    print("\n=== TEST DATA CREATION COMPLETE ===")

if __name__ == "__main__":
    create_test_data()
