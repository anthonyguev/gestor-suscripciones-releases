#!/usr/bin/env python3
"""
Script to fix ExpenseStatus comparison in expense dialog
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def fix_expense_status_comparison():
    """Fix ExpenseStatus comparison"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/views/expenses/expense_dialog.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix the status comparison - compare with string value
    old_comparison = "            if expense_data['status'] == ExpenseStatus.PAID:"
    new_comparison = "            if expense_data['status'] == ExpenseStatus.PAID.value:"
    
    new_content = content.replace(old_comparison, new_comparison)
    
    # Also fix the on_status_changed method
    old_method = "        is_paid = status == ExpenseStatus.PAID.value"
    new_method = "        is_paid = status == ExpenseStatus.PAID.value"
    
    # Check if the method needs fixing
    if "is_paid = status == ExpenseStatus.PAID.value" not in new_content:
        # Find and fix the method
        old_method_line = "        is_paid = status == ExpenseStatus.PAID.value"
        if old_method_line not in new_content:
            # Look for other variations
            if "is_paid = status == 'paid'" in new_content:
                pass  # Already correct
            else:
                # Replace any other variation
                new_content = new_content.replace(
                    "is_paid = status == ExpenseStatus.PAID",
                    "is_paid = status == ExpenseStatus.PAID.value"
                )
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Comparación de ExpenseStatus corregida")

if __name__ == "__main__":
    fix_expense_status_comparison()
