"""
Background tasks for OmniFair AI
"""

import logging
from datetime import datetime, timedelta
from celery import current_task
from sqlalchemy.orm import sessionmaker

from app.celery_app import celery_app
from app.db.database import engine
from app.models.delivery import Delivery, DeliveryStatus
from app.models.driver import Driver
from app.services.ml_service import MLService
from app.services.external_apis import ExternalAPIService
from app.services.fairness_engine import FairnessEngine

logger = logging.getLogger(__name__)

# Create database session for tasks
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@celery_app.task(bind=True)
def update_traffic_and_weather(self, delivery_id: int):
    """Update traffic and weather factors for a delivery"""
    
    db = SessionLocal()
    try:
        delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
        if not delivery:
            logger.error(f"Delivery {delivery_id} not found")
            return {"error": "Delivery not found"}
        
        # Get updated traffic and weather data
        external_api = ExternalAPIService()
        route_info = external_api.get_route_info(
            delivery.pickup_lat,
            delivery.pickup_lng,
            delivery.delivery_lat,
            delivery.delivery_lng
        )
        
        # Update delivery with new factors
        delivery.traffic_factor = route_info['traffic_factor']
        delivery.weather_factor = route_info['weather_factor']
        
        # Recalculate difficulty
        fairness_engine = FairnessEngine(db)
        new_difficulty = fairness_engine.calculate_delivery_difficulty(
            delivery, route_info['traffic_factor'], route_info['weather_factor']
        )
        delivery.final_difficulty_score = new_difficulty
        
        db.commit()
        
        logger.info(f"Updated delivery {delivery_id} with new traffic/weather data")
        return {
            "delivery_id": delivery_id,
            "traffic_factor": route_info['traffic_factor'],
            "weather_factor": route_info['weather_factor'],
            "new_difficulty": new_difficulty
        }
        
    except Exception as e:
        logger.error(f"Failed to update traffic/weather for delivery {delivery_id}: {e}")
        db.rollback()
        return {"error": str(e)}
    finally:
        db.close()

@celery_app.task(bind=True)
def retrain_ml_model(self):
    """Retrain the ML model with latest data"""
    
    db = SessionLocal()
    try:
        ml_service = MLService(db)
        
        # Check if retraining is needed
        if not ml_service.should_retrain_model():
            logger.info("ML model retraining not needed")
            return {"status": "not_needed"}
        
        # Train model
        result = ml_service.train_model()
        
        logger.info(f"ML model retraining completed: {result}")
        return result
        
    except Exception as e:
        logger.error(f"ML model retraining failed: {e}")
        return {"status": "error", "message": str(e)}
    finally:
        db.close()

@celery_app.task(bind=True)
def auto_assign_pending_deliveries(self):
    """Automatically assign pending deliveries"""
    
    db = SessionLocal()
    try:
        # Get pending deliveries older than 5 minutes
        cutoff_time = datetime.utcnow() - timedelta(minutes=5)
        pending_deliveries = db.query(Delivery).filter(
            Delivery.status == DeliveryStatus.PENDING,
            Delivery.created_at <= cutoff_time
        ).limit(20).all()  # Process in batches
        
        if not pending_deliveries:
            return {"message": "No pending deliveries to assign"}
        
        # Get available drivers
        available_drivers = db.query(Driver).filter(Driver.is_available == True).all()
        
        if not available_drivers:
            return {"message": "No available drivers"}
        
        # Assign deliveries
        fairness_engine = FairnessEngine(db)
        assigned_count = 0
        
        for delivery in pending_deliveries:
            try:
                assignment_result = fairness_engine.assign_delivery_fairly(
                    delivery, available_drivers,
                    delivery.traffic_factor or 1.0,
                    delivery.weather_factor or 1.0
                )
                
                # Update delivery
                delivery.driver_id = assignment_result.driver_id
                delivery.status = DeliveryStatus.ASSIGNED
                delivery.total_pay = assignment_result.pay_amount
                delivery.assigned_at = datetime.utcnow()
                
                # Update driver workload
                assigned_driver = next(d for d in available_drivers if d.id == assignment_result.driver_id)
                assigned_driver.current_workload_score += delivery.final_difficulty_score or 1.0
                
                assigned_count += 1
                
            except Exception as e:
                logger.error(f"Failed to assign delivery {delivery.id}: {e}")
                continue
        
        db.commit()
        
        logger.info(f"Auto-assigned {assigned_count} deliveries")
        return {
            "assigned_count": assigned_count,
            "total_pending": len(pending_deliveries)
        }
        
    except Exception as e:
        logger.error(f"Auto-assignment task failed: {e}")
        db.rollback()
        return {"error": str(e)}
    finally:
        db.close()

@celery_app.task(bind=True)
def update_driver_workload_scores(self):
    """Update driver workload scores based on completed deliveries"""
    
    db = SessionLocal()
    try:
        drivers = db.query(Driver).all()
        updated_count = 0
        
        for driver in drivers:
            # Get recent deliveries (last 7 days)
            recent_deliveries = db.query(Delivery).filter(
                Delivery.driver_id == driver.id,
                Delivery.delivered_at >= datetime.utcnow() - timedelta(days=7),
                Delivery.status == DeliveryStatus.COMPLETED
            ).all()
            
            if recent_deliveries:
                # Calculate weekly workload score
                weekly_score = sum(d.final_difficulty_score or 1.0 for d in recent_deliveries)
                driver.weekly_workload_score = weekly_score
                
                # Calculate monthly workload score
                monthly_deliveries = db.query(Delivery).filter(
                    Delivery.driver_id == driver.id,
                    Delivery.delivered_at >= datetime.utcnow() - timedelta(days=30),
                    Delivery.status == DeliveryStatus.COMPLETED
                ).all()
                
                monthly_score = sum(d.final_difficulty_score or 1.0 for d in monthly_deliveries)
                driver.monthly_workload_score = monthly_score
                
                updated_count += 1
        
        db.commit()
        
        logger.info(f"Updated workload scores for {updated_count} drivers")
        return {"updated_drivers": updated_count}
        
    except Exception as e:
        logger.error(f"Workload score update failed: {e}")
        db.rollback()
        return {"error": str(e)}
    finally:
        db.close()

# Periodic tasks
@celery_app.task
def periodic_ml_model_check():
    """Check if ML model needs retraining (runs every hour)"""
    retrain_ml_model.delay()

@celery_app.task
def periodic_auto_assignment():
    """Auto-assign pending deliveries (runs every 5 minutes)"""
    auto_assign_pending_deliveries.delay()

@celery_app.task
def periodic_workload_update():
    """Update driver workload scores (runs every hour)"""
    update_driver_workload_scores.delay()

# Celery beat schedule
celery_app.conf.beat_schedule = {
    'check-ml-model': {
        'task': 'app.tasks.periodic_ml_model_check',
        'schedule': 3600.0,  # Every hour
    },
    'auto-assign-deliveries': {
        'task': 'app.tasks.periodic_auto_assignment',
        'schedule': 300.0,  # Every 5 minutes
    },
    'update-workload-scores': {
        'task': 'app.tasks.periodic_workload_update',
        'schedule': 3600.0,  # Every hour
    },
}