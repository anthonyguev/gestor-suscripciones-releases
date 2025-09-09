#!/usr/bin/env python3
"""
Script to fix field mapping between expense dialog and model
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def fix_expense_field_mapping():
    """Fix field mapping in expense controller"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/controllers/expense_controller.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the create_expense method and add field mapping
    old_processing = """            # Process the data before creating expense
            processed_data = expense_data.copy()
            
            # Handle category - remove it since we don't have category field in Expense model
            if 'category' in processed_data:
                del processed_data['category']
            
            # Handle status - convert string to enum if needed
            if 'status' in processed_data and isinstance(processed_data['status'], str):
                from models.expense import ExpenseStatus
                processed_data['status'] = ExpenseStatus(processed_data['status'])"""

    new_processing = """            # Process the data before creating expense
            processed_data = expense_data.copy()
            
            # Handle category - remove it since we don't have category field in Expense model
            if 'category' in processed_data:
                del processed_data['category']
            
            # Handle description -> notes mapping
            if 'description' in processed_data:
                processed_data['notes'] = processed_data.pop('description')
            
            # Handle document_type and document_number - remove if not in model
            fields_to_remove = ['document_type', 'document_number', 'payment_method']
            for field in fields_to_remove:
                if field in processed_data:
                    del processed_data[field]
            
            # Handle status - convert string to enum if needed
            if 'status' in processed_data and isinstance(processed_data['status'], str):
                from models.expense import ExpenseStatus
                processed_data['status'] = ExpenseStatus(processed_data['status'])"""

    new_content = content.replace(old_processing, new_processing)
    
    # Also fix the update method
    old_update_processing = """            # Process the data before updating
            processed_data = expense_data.copy()
            
            # Handle category - remove it since we don't have category field
            if 'category' in processed_data:
                del processed_data['category']
            
            # Handle status - convert string to enum if needed
            if 'status' in processed_data and isinstance(processed_data['status'], str):
                from models.expense import ExpenseStatus
                processed_data['status'] = ExpenseStatus(processed_data['status'])"""

    new_update_processing = """            # Process the data before updating
            processed_data = expense_data.copy()
            
            # Handle category - remove it since we don't have category field
            if 'category' in processed_data:
                del processed_data['category']
            
            # Handle description -> notes mapping
            if 'description' in processed_data:
                processed_data['notes'] = processed_data.pop('description')
            
            # Handle document_type and document_number - remove if not in model
            fields_to_remove = ['document_type', 'document_number', 'payment_method']
            for field in fields_to_remove:
                if field in processed_data:
                    del processed_data[field]
            
            # Handle status - convert string to enum if needed
            if 'status' in processed_data and isinstance(processed_data['status'], str):
                from models.expense import ExpenseStatus
                processed_data['status'] = ExpenseStatus(processed_data['status'])"""

    new_content = new_content.replace(old_update_processing, new_update_processing)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Mapeo de campos corregido")
    print("✅ description -> notes")
    print("✅ Campos no válidos removidos")

if __name__ == "__main__":
    fix_expense_field_mapping()
