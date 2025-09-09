"""
Expense Controller
"""
from models.base import SessionLocal
from models.expense import Expense, ExpenseStatus, ExpenseCategory
from models.provider import Provider
import logging
from datetime import datetime, date

logger = logging.getLogger(__name__)

class ExpenseController:
    """Controller for expense operations"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def get_all_expenses(self):
        """Get all expenses"""
        try:
            return self.db.query(Expense).all()
        except Exception as e:
            logger.error(f"Error getting expenses: {e}")
            raise
    
    def get_expense_by_id(self, expense_id):
        """Get expense by ID"""
        try:
            return self.db.query(Expense).filter(Expense.id == expense_id).first()
        except Exception as e:
            logger.error(f"Error getting expense {expense_id}: {e}")
            raise
    
    def get_pending_expenses(self):
        """Get pending expenses"""
        try:
            return self.db.query(Expense).filter(Expense.status == ExpenseStatus.PENDING).all()
        except Exception as e:
            logger.error(f"Error getting pending expenses: {e}")
            raise
    
    def get_expenses_by_provider(self, provider_id):
        """Get expenses by provider"""
        try:
            return self.db.query(Expense).filter(Expense.provider_id == provider_id).all()
        except Exception as e:
            logger.error(f"Error getting expenses for provider {provider_id}: {e}")
            raise
    
    def get_expenses_by_date_range(self, start_date, end_date):
        """Get expenses by date range"""
        try:
            return self.db.query(Expense).filter(
                Expense.expense_date >= start_date,
                Expense.expense_date <= end_date
            ).all()
        except Exception as e:
            logger.error(f"Error getting expenses by date range: {e}")
            raise
    
    def create_expense(self, expense_data):
        """Create new expense"""
        try:
            # Process the data before creating expense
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
                processed_data['status'] = ExpenseStatus(processed_data['status'])
            
            # Create expense with processed data
            expense = Expense(**processed_data)
            
            # Calculate total
            expense.calculate_total()
            
            # Validate
            errors = expense.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.add(expense)
            self.db.commit()
            self.db.refresh(expense)
            
            logger.info(f"Expense {expense.id} created successfully")
            return expense
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating expense: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def update_expense(self, expense_id, expense_data):
        """Update expense"""
        try:
            expense = self.get_expense_by_id(expense_id)
            if not expense:
                raise ValueError(f"Gasto {expense_id} no encontrado")
            
            # Process the data before updating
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
                raise ValueError(", ".join(errors))
            
            self.db.commit()
            logger.info(f"Expense {expense_id} updated successfully")
            return expense
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating expense {expense_id}: {e}")
            raise
    
    def delete_expense(self, expense_id):
        """Delete expense"""
        try:
            expense = self.get_expense_by_id(expense_id)
            if not expense:
                raise ValueError(f"Gasto {expense_id} no encontrado")
            
            self.db.delete(expense)
            self.db.commit()
            logger.info(f"Expense {expense_id} deleted successfully")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting expense {expense_id}: {e}")
            raise
    
    def mark_as_paid(self, expense_id, payment_data):
        """Mark expense as paid"""
        try:
            expense = self.get_expense_by_id(expense_id)
            if not expense:
                raise ValueError(f"Gasto {expense_id} no encontrado")
            
            expense.mark_as_paid(
                payment_date=payment_data.get('payment_date'),
                reference=payment_data.get('reference'),
                payment_method_id=payment_data.get('payment_method_id')
            )
            
            self.db.commit()
            logger.info(f"Expense {expense_id} marked as paid")
            return expense
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error marking expense {expense_id} as paid: {e}")
            raise
    
    def get_expense_categories(self):
        """Get all expense categories"""
        try:
            return self.db.query(ExpenseCategory).filter(ExpenseCategory.is_active == True).all()
        except Exception as e:
            logger.error(f"Error getting expense categories: {e}")
            raise
    
    def create_category(self, name, description=None):
        """Create expense category"""
        try:
            category = ExpenseCategory(name=name, description=description)
            self.db.add(category)
            self.db.commit()
            return category
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating category: {e}")
            raise
    
    def get_expense_summary(self, start_date=None, end_date=None):
        """Get expense summary statistics"""
        try:
            query = self.db.query(Expense)
            
            if start_date and end_date:
                query = query.filter(
                    Expense.expense_date >= start_date,
                    Expense.expense_date <= end_date
                )
            
            expenses = query.all()
            
            total = sum(e.total for e in expenses)
            pending = sum(e.total for e in expenses if e.status == ExpenseStatus.PENDING)
            paid = sum(e.total for e in expenses if e.status == ExpenseStatus.PAID)
            
            return {
                'total': total,
                'pending': pending,
                'paid': paid,
                'count': len(expenses),
                'pending_count': len([e for e in expenses if e.status == ExpenseStatus.PENDING]),
                'paid_count': len([e for e in expenses if e.status == ExpenseStatus.PAID])
            }
            
        except Exception as e:
            logger.error(f"Error getting expense summary: {e}")
            raise
    
    def __del__(self):
        """Close database session"""
        if hasattr(self, 'db'):
            self.db.close()
