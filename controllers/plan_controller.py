"""
Plan Controller
"""
from models.base import SessionLocal
from models.plan import Plan
from models.audit import AuditLog
import logging
import json

logger = logging.getLogger(__name__)

class PlanController:
    """Controller for plan operations"""
    
    def __init__(self):
        self.db = SessionLocal()
        
    def get_all_plans(self, active_only=False):
        """Get all plans"""
        try:
            query = self.db.query(Plan)
            if active_only:
                query = query.filter(Plan.is_active == True)
            return query.all()
        except Exception as e:
            logger.error(f"Error getting plans: {e}")
            raise
            
    def get_plan_by_id(self, plan_id):
        """Get plan by ID"""
        try:
            return self.db.query(Plan).filter(Plan.id == plan_id).first()
        except Exception as e:
            logger.error(f"Error getting plan {plan_id}: {e}")
            raise
            
    def get_plan_by_name(self, name):
        """Get plan by name"""
        try:
            return self.db.query(Plan).filter(Plan.name == name).first()
        except Exception as e:
            logger.error(f"Error getting plan by name {name}: {e}")
            raise
            
    def create_plan(self, plan_data):
        """Create new plan"""
        try:
            # Check if name already exists
            existing = self.get_plan_by_name(plan_data['name'])
            if existing:
                raise ValueError(f"Plan con nombre '{plan_data['name']}' ya existe")
            
            # Create plan
            plan = Plan(**plan_data)
            
            # Calculate total
            plan.calculate_total()
            
            # Validate
            errors = plan.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.add(plan)
            self.db.commit()
            self.db.refresh(plan)
            
            # Log action
            self._log_action('CREATE', 'plan', plan.id, None, plan_data)
            
            logger.info(f"Plan {plan.name} created successfully")
            return plan
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating plan: {e}")
            raise
            
    def update_plan(self, plan_id, plan_data):
        """Update plan"""
        try:
            plan = self.get_plan_by_id(plan_id)
            if not plan:
                raise ValueError(f"Plan {plan_id} no encontrado")
            
            # Check for active subscriptions if deactivating
            if not plan_data.get('is_active', True) and plan.is_active:
                from models.subscription import SubscriptionStatus
                active_subs = [s for s in plan.subscriptions 
                              if s.status == SubscriptionStatus.ACTIVE]
                if active_subs:
                    raise ValueError(f"Plan tiene {len(active_subs)} suscripciones activas")
            
            # Save old values for audit
            old_values = {
                'name': plan.name,
                'subtotal': plan.subtotal,
                'total': plan.total,
                'is_active': plan.is_active
            }
            
            # Update fields
            for key, value in plan_data.items():
                if hasattr(plan, key):
                    setattr(plan, key, value)
            
            # Recalculate total
            plan.calculate_total()
            
            # Validate
            errors = plan.validate()
            if errors:
                raise ValueError(", ".join(errors))
            
            self.db.commit()
            
            # Log action
            self._log_action('UPDATE', 'plan', plan_id, old_values, plan_data)
            
            logger.info(f"Plan {plan.name} updated successfully")
            return plan
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating plan {plan_id}: {e}")
            raise
            
    def delete_plan(self, plan_id):
        """Delete plan"""
        try:
            plan = self.get_plan_by_id(plan_id)
            if not plan:
                raise ValueError(f"Plan {plan_id} no encontrado")
            
            # Check for subscriptions
            if plan.subscriptions:
                raise ValueError(f"Plan tiene {len(plan.subscriptions)} suscripciones asociadas")
            
            # Save data for audit
            old_values = {
                'name': plan.name,
                'total': plan.total
            }
            
            self.db.delete(plan)
            self.db.commit()
            
            # Log action
            self._log_action('DELETE', 'plan', plan_id, old_values, None)
            
            logger.info(f"Plan {plan_id} deleted successfully")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting plan {plan_id}: {e}")
            raise
            
    def toggle_plan_status(self, plan_id):
        """Toggle plan active status"""
        try:
            plan = self.get_plan_by_id(plan_id)
            if not plan:
                raise ValueError(f"Plan {plan_id} no encontrado")
            
            # Check for active subscriptions if deactivating
            if plan.is_active:
                from models.subscription import SubscriptionStatus
                active_subs = [s for s in plan.subscriptions 
                              if s.status == SubscriptionStatus.ACTIVE]
                if active_subs:
                    raise ValueError(f"Plan tiene {len(active_subs)} suscripciones activas")
            
            old_status = plan.is_active
            plan.is_active = not plan.is_active
            
            self.db.commit()
            
            # Log action
            self._log_action(
                'STATUS_CHANGE', 
                'plan', 
                plan_id, 
                {'is_active': old_status}, 
                {'is_active': plan.is_active}
            )
            
            logger.info(f"Plan {plan_id} status toggled to {plan.is_active}")
            return plan
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error toggling plan {plan_id} status: {e}")
            raise
            
    def search_plans(self, search_term):
        """Search plans"""
        try:
            search_term = f"%{search_term}%"
            return self.db.query(Plan).filter(
                (Plan.name.ilike(search_term)) |
                (Plan.description.ilike(search_term))
            ).all()
        except Exception as e:
            logger.error(f"Error searching plans: {e}")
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
