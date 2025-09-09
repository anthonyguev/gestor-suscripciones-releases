#!/usr/bin/env python3
"""
Script to fix provider loading in expense dialog
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def fix_expense_providers():
    """Fix provider loading in expense dialog"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/views/expenses/expense_dialog.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix the load_providers method
    old_method = """    def load_providers(self):
        \"\"\"Load providers into combo box\"\"\"
        try:
            providers = self.provider_controller.get_all_providers()
            self.provider_combo.clear()
            self.provider_combo.addItem("-- Seleccionar Proveedor --", None)
            
            for provider in providers:
                if provider.status.value == 'active':
                    display_name = f"{provider.name} ({provider.document_number})"
                    self.provider_combo.addItem(display_name, provider.id)
        except Exception as e:
            logger.error(f"Error loading providers: {e}")"""

    new_method = """    def load_providers(self):
        \"\"\"Load providers into combo box\"\"\"
        try:
            providers = self.provider_controller.get_all_providers()
            self.provider_combo.clear()
            self.provider_combo.addItem("-- Seleccionar Proveedor --", None)
            
            for provider in providers:
                if provider.is_active:  # Use is_active boolean field
                    display_name = f"{provider.display_name} ({provider.document_number})"
                    self.provider_combo.addItem(display_name, provider.id)
                    
            logger.info(f"Loaded {len([p for p in providers if p.is_active])} active providers")
        except Exception as e:
            logger.error(f"Error loading providers: {e}")
            import traceback
            traceback.print_exc()"""

    new_content = content.replace(old_method, new_method)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Método load_providers corregido")

if __name__ == "__main__":
    fix_expense_providers()
