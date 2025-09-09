"""
Provider Controller
"""
from models.base import SessionLocal
from models.provider import Provider, ProviderCategory, ProviderStatus
from models.client import DocumentType
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class ProviderController:
    """Controller for provider operations"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def get_all_providers(self):
        """Get all providers"""
        try:
            return self.db.query(Provider).all()
        except Exception as e:
            logger.error(f"Error getting providers: {e}")
            raise
    
    def get_provider_by_id(self, provider_id):
        """Get provider by ID"""
        try:
            return self.db.query(Provider).filter(Provider.id == provider_id).first()
        except Exception as e:
            logger.error(f"Error getting provider {provider_id}: {e}")
            raise
    
    def get_active_providers(self):
        """Get active providers"""
        try:
            return self.db.query(Provider).filter(Provider.is_active == True).all()
        except Exception as e:
            logger.error(f"Error getting active providers: {e}")
            raise
    
    def create_provider(self, provider_data):
        """Create new provider"""
        try:
            provider = Provider(**provider_data)
            
            # Validate
            errors = provider.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.add(provider)
            self.db.commit()
            self.db.refresh(provider)
            
            logger.info(f"Provider {provider.id} created successfully")
            return provider
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating provider: {e}")
            raise
    
    def update_provider(self, provider_id, provider_data):
        """Update provider"""
        try:
            provider = self.get_provider_by_id(provider_id)
            if not provider:
                raise ValueError(f"Proveedor {provider_id} no encontrado")
            
            # Update fields
            for key, value in provider_data.items():
                if hasattr(provider, key):
                    setattr(provider, key, value)
            
            # Validate
            errors = provider.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.commit()
            logger.info(f"Provider {provider_id} updated successfully")
            return provider
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating provider {provider_id}: {e}")
            raise
    
    def delete_provider(self, provider_id):
        """Delete provider"""
        try:
            provider = self.get_provider_by_id(provider_id)
            if not provider:
                raise ValueError(f"Proveedor {provider_id} no encontrado")
            
            self.db.delete(provider)
            self.db.commit()
            logger.info(f"Provider {provider_id} deleted successfully")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting provider {provider_id}: {e}")
            raise
    
    def get_provider_categories(self):
        """Get all provider categories"""
        try:
            return self.db.query(ProviderCategory).filter(ProviderCategory.is_active == True).all()
        except Exception as e:
            logger.error(f"Error getting provider categories: {e}")
            raise
    
    def create_category(self, name, description=None):
        """Create provider category"""
        try:
            category = ProviderCategory(name=name, description=description)
            self.db.add(category)
            self.db.commit()
            return category
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating category: {e}")
            raise
    
    def search_providers(self, query):
        """Search providers by name or document"""
        try:
            return self.db.query(Provider).filter(
                (Provider.business_name.contains(query)) |
                (Provider.commercial_name.contains(query)) |
                (Provider.document_number.contains(query))
            ).all()
        except Exception as e:
            logger.error(f"Error searching providers: {e}")
            raise
    
    def __del__(self):
        """Close database session"""
        if hasattr(self, 'db'):
            self.db.close()
