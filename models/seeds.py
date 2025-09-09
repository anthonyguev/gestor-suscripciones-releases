"""
Database Seeds - Default data initialization
"""
from .base import SessionLocal
from .user import User, Role
from .payment import PaymentMethod, BankAccount
from .expense import ExpenseCategory
from .provider import ProviderCategory
from config.settings import (
    DEFAULT_PAYMENT_METHODS, 
    DEFAULT_BANK_ACCOUNTS, 
    DEFAULT_EXPENSE_CATEGORIES
)
import json
import logging

logger = logging.getLogger(__name__)

def create_default_data():
    """Create default data for the application"""
    db = SessionLocal()
    
    try:
        # Create default roles
        roles_data = [
            {
                'name': 'Administrador',
                'description': 'Acceso total al sistema',
                'permissions': json.dumps(['*'])
            },
            {
                'name': 'Operador',
                'description': 'Acceso limitado a operaciones diarias',
                'permissions': json.dumps([
                    'clients.view', 'clients.create', 'clients.edit',
                    'subscriptions.view', 'subscriptions.create', 'subscriptions.edit',
                    'payments.view', 'payments.create', 'payments.edit',
                    'plans.view',
                    'reports.view'
                ])
            },
            {
                'name': 'Visualizador',
                'description': 'Solo puede ver información',
                'permissions': json.dumps([
                    'clients.view',
                    'subscriptions.view',
                    'payments.view',
                    'plans.view',
                    'reports.view'
                ])
            }
        ]
        
        for role_data in roles_data:
            if not db.query(Role).filter_by(name=role_data['name']).first():
                role = Role(**role_data)
                db.add(role)
        
        # Create default admin user
        admin = db.query(User).filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@example.com',
                full_name='Administrador del Sistema'
            )
            admin.set_password('admin123')  # Default password
            
            admin_role = db.query(Role).filter_by(name='Administrador').first()
            if admin_role:
                admin.roles.append(admin_role)
            
            db.add(admin)
        
        # Create default payment methods
        for method_name in DEFAULT_PAYMENT_METHODS:
            if not db.query(PaymentMethod).filter_by(name=method_name).first():
                method = PaymentMethod(name=method_name)
                db.add(method)
        
        # Create default bank accounts
        for account_name in DEFAULT_BANK_ACCOUNTS:
            if not db.query(BankAccount).filter_by(name=account_name).first():
                bank_name = account_name.split(' - ')[0]
                account_type = account_name.split(' - ')[1] if ' - ' in account_name else 'Ahorros'
                account = BankAccount(
                    name=account_name,
                    bank_name=bank_name,
                    account_type=account_type
                )
                db.add(account)
        
        # Create default expense categories
        for category_name in DEFAULT_EXPENSE_CATEGORIES:
            if not db.query(ExpenseCategory).filter_by(name=category_name).first():
                category = ExpenseCategory(name=category_name)
                db.add(category)
        
        # Create default provider categories
        provider_categories = [
            'Servicios de Internet',
            'Servicios de Hosting',
            'Software y Licencias',
            'Marketing Digital',
            'Servicios Profesionales',
            'Equipos y Hardware',
            'Oficina y Suministros',
            'Otros'
        ]
        
        for category_name in provider_categories:
            if not db.query(ProviderCategory).filter_by(name=category_name).first():
                category = ProviderCategory(name=category_name)
                db.add(category)
        
        db.commit()
        logger.info("Default data created successfully")
        
    except Exception as e:
        logger.error(f"Error creating default data: {e}")
        db.rollback()
        raise
    finally:
        db.close()
