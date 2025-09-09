#!/usr/bin/env python3
"""
Script to fix expense calculation method to handle None values
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def fix_expense_calculation():
    """Fix calculate_total method to handle None values"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/models/expense.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find and replace the calculate_total method
    old_method = """    def calculate_total(self):
        \"\"\"Calculate total based on subtotal and IGV settings\"\"\"
        if self.includes_igv:
            # Subtotal already includes IGV, calculate IGV amount for display
            self.total = self.subtotal
            # Calculate IGV amount from total
            self.igv_amount = self.total - (self.total / (1 + self.igv_percentage / 100))
        else:
            # Add IGV to subtotal
            self.igv_amount = self.subtotal * (self.igv_percentage / 100)
            self.total = self.subtotal + self.igv_amount
        return self.total"""

    new_method = """    def calculate_total(self):
        \"\"\"Calculate total based on subtotal and IGV settings\"\"\"
        # Ensure we have valid values
        if self.subtotal is None:
            self.subtotal = 0.0
        if self.igv_percentage is None:
            self.igv_percentage = 18.0
            
        if self.includes_igv:
            # Subtotal already includes IGV, calculate IGV amount for display
            self.total = self.subtotal
            # Calculate IGV amount from total
            if self.total and self.total > 0:
                self.igv_amount = self.total - (self.total / (1 + self.igv_percentage / 100))
            else:
                self.igv_amount = 0.0
        else:
            # Add IGV to subtotal
            self.igv_amount = self.subtotal * (self.igv_percentage / 100)
            self.total = self.subtotal + self.igv_amount
        
        # Ensure values are not None
        if self.total is None:
            self.total = 0.0
        if self.igv_amount is None:
            self.igv_amount = 0.0
            
        return self.total"""

    new_content = content.replace(old_method, new_method)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Método calculate_total corregido")
    print("✅ Ahora maneja valores None correctamente")

if __name__ == "__main__":
    fix_expense_calculation()
