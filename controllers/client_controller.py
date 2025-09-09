"""
Client Controller
"""
from models.base import SessionLocal
from models.client import Client
from models.audit import AuditLog
import logging
import json
import shutil
import os
from pathlib import Path
from config.settings import RESOURCES_DIR

logger = logging.getLogger(__name__)

class ClientController:
    """Controller for client operations"""
    
    def __init__(self):
        self.db = SessionLocal()
        
    def get_all_clients(self, active_only=False):
        """Get all clients"""
        try:
            query = self.db.query(Client)
            if active_only:
                query = query.filter(Client.is_active == True)
            return query.all()
        except Exception as e:
            logger.error(f"Error getting clients: {e}")
            raise
            
    def get_client_by_id(self, client_id):
        """Get client by ID"""
        try:
            return self.db.query(Client).filter(Client.id == client_id).first()
        except Exception as e:
            logger.error(f"Error getting client {client_id}: {e}")
            raise
            
    def get_client_by_document(self, document_number):
        """Get client by document number"""
        try:
            return self.db.query(Client).filter(
                Client.document_number == document_number
            ).first()
        except Exception as e:
            logger.error(f"Error getting client by document {document_number}: {e}")
            raise
            
    def create_client(self, client_data):
        """Create new client"""
        try:
            # Check if document number already exists
            existing = self.get_client_by_document(client_data['document_number'])
            if existing:
                raise ValueError(f"Cliente con documento {client_data['document_number']} ya existe")
            
            # Handle logo file
            if client_data.get('logo_path'):
                client_data['logo_path'] = self._save_logo(
                    client_data['logo_path'], 
                    client_data['document_number']
                )
            
            # Create client
            client = Client(**client_data)
            
            # Validate
            errors = client.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.add(client)
            self.db.commit()
            self.db.refresh(client)
            
            # Log action
            self._log_action('CREATE', 'client', client.id, None, client_data)
            
            logger.info(f"Client {client.business_name} created successfully")
            return client
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating client: {e}")
            raise
            
    def update_client(self, client_id, client_data):
        """Update client"""
        try:
            client = self.get_client_by_id(client_id)
            if not client:
                raise ValueError(f"Cliente {client_id} no encontrado")
            
            # Save old values for audit
            old_values = {
                'document_type': client.document_type.value,
                'document_number': client.document_number,
                'business_name': client.business_name,
                'commercial_name': client.commercial_name,
                'is_active': client.is_active
            }
            
            # Handle logo file
            if client_data.get('logo_path') and client_data['logo_path'] != client.logo_path:
                client_data['logo_path'] = self._save_logo(
                    client_data['logo_path'], 
                    client.document_number
                )
                # Delete old logo if exists
                if client.logo_path and os.path.exists(client.logo_path):
                    os.remove(client.logo_path)
            
            # Update fields
            for key, value in client_data.items():
                if hasattr(client, key):
                    setattr(client, key, value)
            
            # Validate
            errors = client.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.commit()
            
            # Log action
            self._log_action('UPDATE', 'client', client_id, old_values, client_data)
            
            logger.info(f"Client {client.business_name} updated successfully")
            return client
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating client {client_id}: {e}")
            raise
            
    def delete_client(self, client_id):
        """Delete client"""
        try:
            client = self.get_client_by_id(client_id)
            if not client:
                raise ValueError(f"Cliente {client_id} no encontrado")
            
            # Check for active subscriptions
            from models.subscription import SubscriptionStatus
            active_subs = [s for s in client.subscriptions 
                          if s.status == SubscriptionStatus.ACTIVE]
            if active_subs:
                raise ValueError(f"Cliente tiene {len(active_subs)} suscripciones activas")
            
            # Save data for audit
            old_values = {
                'business_name': client.business_name,
                'document_number': client.document_number
            }
            
            # Delete logo if exists
            if client.logo_path and os.path.exists(client.logo_path):
                os.remove(client.logo_path)
            
            self.db.delete(client)
            self.db.commit()
            
            # Log action
            self._log_action('DELETE', 'client', client_id, old_values, None)
            
            logger.info(f"Client {client_id} deleted successfully")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting client {client_id}: {e}")
            raise
            
    def toggle_client_status(self, client_id):
        """Toggle client active status"""
        try:
            client = self.get_client_by_id(client_id)
            if not client:
                raise ValueError(f"Cliente {client_id} no encontrado")
            
            old_status = client.is_active
            client.is_active = not client.is_active
            
            self.db.commit()
            
            # Log action
            self._log_action(
                'STATUS_CHANGE', 
                'client', 
                client_id, 
                {'is_active': old_status}, 
                {'is_active': client.is_active}
            )
            
            logger.info(f"Client {client_id} status toggled to {client.is_active}")
            return client
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error toggling client {client_id} status: {e}")
            raise
            
    def search_clients(self, search_term):
        """Search clients"""
        try:
            search_term = f"%{search_term}%"
            return self.db.query(Client).filter(
                (Client.business_name.ilike(search_term)) |
                (Client.commercial_name.ilike(search_term)) |
                (Client.document_number.ilike(search_term)) |
                (Client.email.ilike(search_term))
            ).all()
        except Exception as e:
            logger.error(f"Error searching clients: {e}")
            raise
            
    def _save_logo(self, source_path, document_number):
        """Save logo file to resources directory"""
        try:
            # Create logos directory
            logos_dir = RESOURCES_DIR / "logos"
            logos_dir.mkdir(exist_ok=True)
            
            # Get file extension
            ext = Path(source_path).suffix
            
            # Create destination path
            dest_filename = f"client_{document_number}{ext}"
            dest_path = logos_dir / dest_filename
            
            # Copy file
            shutil.copy2(source_path, dest_path)
            
            return str(dest_path)
            
        except Exception as e:
            logger.error(f"Error saving logo: {e}")
            raise
            
    def _log_action(self, action, entity_type, entity_id, old_values, new_values):
        """Log action to audit trail"""
        try:
            # Convert enum values to strings for JSON serialization
            def serialize_value(obj):
                if hasattr(obj, 'value'):  # Enum
                    return obj.value
                elif hasattr(obj, 'isoformat'):  # Date/datetime
                    return obj.isoformat()
                else:
                    return str(obj)
            
            log = AuditLog(
                user_id=1,  # TODO: Get from current user session
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                old_values=json.dumps(old_values, default=serialize_value) if old_values else None,
                new_values=json.dumps(new_values, default=serialize_value) if new_values else None
            )
            self.db.add(log)
            self.db.commit()
        except Exception as e:
            logger.error(f"Error logging action: {e}")
            
    def __del__(self):
        """Close database session"""
        if hasattr(self, 'db'):
            self.db.close()
