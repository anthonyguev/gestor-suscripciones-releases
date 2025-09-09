#!/usr/bin/env python3
"""
Script to fix DocumentType.OTHER error in providers module
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def fix_document_type_error():
    """Fix DocumentType enum to include OTHER option"""
    
    # 1. Add OTHER to DocumentType enum
    client_model_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/models/client.py"
    
    with open(client_model_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace the DocumentType enum
    old_enum = """class DocumentType(enum.Enum):
    DNI = "DNI"
    RUC = "RUC"
    CE = "CE"  # Carnet de Extranjería
    PASSPORT = "PASSPORT\""""
    
    new_enum = """class DocumentType(enum.Enum):
    DNI = "DNI"
    RUC = "RUC"
    CE = "CE"  # Carnet de Extranjería
    PASSPORT = "PASSPORT"
    OTHER = "OTHER"  # Otros tipos de documento"""
    
    new_content = content.replace(old_enum, new_enum)
    
    with open(client_model_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ DocumentType enum actualizado con opción OTHER")
    
    # 2. Update provider dialog to handle the combo box properly
    provider_dialog_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/views/providers/provider_dialog.py"
    
    with open(provider_dialog_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix the document type mapping
    old_mapping = """            doc_type_map = {
                'RUC': DocumentType.RUC,
                'DNI': DocumentType.DNI,
                'CE': DocumentType.CE,
                'Otro': DocumentType.OTHER
            }
            
            provider_data = {
                'business_name': self.name_input.text().strip(),
                'document_type': doc_type_map.get(self.doc_type_combo.currentText(), DocumentType.OTHER),"""
    
    new_mapping = """            doc_type_map = {
                'RUC': DocumentType.RUC,
                'DNI': DocumentType.DNI,
                'CE': DocumentType.CE,
                'PASSPORT': DocumentType.PASSPORT,
                'Otro': DocumentType.OTHER
            }
            
            provider_data = {
                'business_name': self.name_input.text().strip(),
                'document_type': doc_type_map.get(self.doc_type_combo.currentText(), DocumentType.DNI),"""
    
    new_content = content.replace(old_mapping, new_mapping)
    
    with open(provider_dialog_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Diálogo de proveedores actualizado")
    
    # 3. Check if combo box items need to be updated
    if 'self.doc_type_combo.addItems(["RUC", "DNI", "CE", "Otro"])' in content:
        new_content = new_content.replace(
            'self.doc_type_combo.addItems(["RUC", "DNI", "CE", "Otro"])',
            'self.doc_type_combo.addItems(["RUC", "DNI", "CE", "PASSPORT", "Otro"])'
        )
        
        with open(provider_dialog_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print("✅ Opciones del combo box actualizadas")

if __name__ == "__main__":
    fix_document_type_error()
