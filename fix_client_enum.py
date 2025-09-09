#!/usr/bin/env python3
"""
Script to fix duplicate OTHER in DocumentType enum
"""

def fix_client_enum():
    """Remove duplicate OTHER from DocumentType enum"""
    
    file_path = "/home/dev1/Proyectos/CONTROL/subscription_manager/models/client.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Find and fix the enum
    new_lines = []
    in_enum = False
    other_added = False
    
    for line in lines:
        if 'class DocumentType(enum.Enum):' in line:
            in_enum = True
            new_lines.append(line)
        elif in_enum and line.strip().startswith('OTHER = "OTHER"'):
            if not other_added:
                new_lines.append('    OTHER = "OTHER"  # Otros tipos de documento\n')
                other_added = True
            # Skip duplicate
        elif in_enum and (line.strip() == '' or line.startswith('class ')):
            in_enum = False
            new_lines.append(line)
        else:
            new_lines.append(line)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    
    print("✅ Enum DocumentType corregido - duplicado eliminado")

if __name__ == "__main__":
    fix_client_enum()
