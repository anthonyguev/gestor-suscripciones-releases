#!/usr/bin/env python3
"""
Script to fix ExpenseCategoryType enum error in expense dialog
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def fix_expense_category_error():
    """Fix ExpenseCategoryType enum error"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/views/expenses/expense_dialog.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix the category assignment - use .value to get string value
    old_line = "                'category': ExpenseCategoryType(self.category_combo.currentText()),"
    new_line = "                'category': self.category_combo.currentText(),"
    
    new_content = content.replace(old_line, new_line)
    
    # Also fix status assignment for consistency
    old_status = "                'status': ExpenseStatus(self.status_combo.currentText()),"
    new_status = "                'status': self.status_combo.currentText(),"
    
    new_content = new_content.replace(old_status, new_status)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Error de ExpenseCategoryType corregido")
    print("✅ Los enums ahora se pasan como strings")

if __name__ == "__main__":
    fix_expense_category_error()
