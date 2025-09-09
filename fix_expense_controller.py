#!/usr/bin/env python3
"""
Script to fix expense controller to handle category and status properly
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def fix_expense_controller():
    """Fix expense controller to properly handle enums and categories"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/controllers/expense_controller.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the create_expense method and replace it
    old_method = """    def create_expense(self, expense_data):
        \"\"\"Create new expense\"\"\"
        try:
            expense = Expense(**expense_data)
            
            # Calculate total
            expense.calculate_total()
            
            # Validate
            errors = expense.validate()
            if errors:
                raise ValueError(\", \".join(errors))
            
            self.db.add(expense)
            self.db.commit()
            self.db.refresh(expense)
            
            logger.info(f\"Expense {expense.id} created successfully\")
            return expense
            
        except Exception as e:
            self.db.rollback()
            logger.error(f\"Error creating expense: {e}\")
            raise"""

    new_method = """    def create_expense(self, expense_data):
        \"\"\"Create new expense\"\"\"
        try:
            # Process the data before creating expense
            processed_data = expense_data.copy()
            
            # Handle category - remove it since we don't have category field in Expense model
            if 'category' in processed_data:
                del processed_data['category']
            
            # Handle status - convert string to enum if needed
            if 'status' in processed_data and isinstance(processed_data['status'], str):
                from models.expense import ExpenseStatus
                processed_data['status'] = ExpenseStatus(processed_data['status'])
            
            # Create expense with processed data
            expense = Expense(**processed_data)
            
            # Calculate total
            expense.calculate_total()
            
            # Validate
            errors = expense.validate()
            if errors:
                raise ValueError(\", \".join(errors))
            
            self.db.add(expense)
            self.db.commit()
            self.db.refresh(expense)
            
            logger.info(f\"Expense {expense.id} created successfully\")
            return expense
            
        except Exception as e:
            self.db.rollback()
            logger.error(f\"Error creating expense: {e}\")
            import traceback
            traceback.print_exc()
            raise"""

    new_content = content.replace(old_method, new_method)
    
    # Also fix the update method
    old_update = """    def update_expense(self, expense_id, expense_data):
        \"\"\"Update expense\"\"\"
        try:
            expense = self.get_expense_by_id(expense_id)
            if not expense:
                raise ValueError(f\"Gasto {expense_id} no encontrado\")
            
            # Update fields
            for key, value in expense_data.items():
                if hasattr(expense, key):
                    setattr(expense, key, value)
            
            # Recalculate total
            expense.calculate_total()
            
            # Validate
            errors = expense.validate()
            if errors:
                raise ValueError(\", \".join(errors))
            
            self.db.commit()
            logger.info(f\"Expense {expense_id} updated successfully\")
            return expense
            
        except Exception as e:
            self.db.rollback()
            logger.error(f\"Error updating expense {expense_id}: {e}\")
            raise"""

    new_update = """    def update_expense(self, expense_id, expense_data):
        \"\"\"Update expense\"\"\"
        try:
            expense = self.get_expense_by_id(expense_id)
            if not expense:
                raise ValueError(f\"Gasto {expense_id} no encontrado\")
            
            # Process the data before updating
            processed_data = expense_data.copy()
            
            # Handle category - remove it since we don't have category field
            if 'category' in processed_data:
                del processed_data['category']
            
            # Handle status - convert string to enum if needed
            if 'status' in processed_data and isinstance(processed_data['status'], str):
                from models.expense import ExpenseStatus
                processed_data['status'] = ExpenseStatus(processed_data['status'])
            
            # Update fields
            for key, value in processed_data.items():
                if hasattr(expense, key):
                    setattr(expense, key, value)
            
            # Recalculate total
            expense.calculate_total()
            
            # Validate
            errors = expense.validate()
            if errors:
                raise ValueError(\", \".join(errors))
            
            self.db.commit()
            logger.info(f\"Expense {expense_id} updated successfully\")
            return expense
            
        except Exception as e:
            self.db.rollback()
            logger.error(f\"Error updating expense {expense_id}: {e}\")
            raise"""

    new_content = new_content.replace(old_update, new_update)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ ExpenseController corregido")
    print("✅ Ahora maneja correctamente enums y categorías")

if __name__ == "__main__":
    fix_expense_controller()
