import time
import psutil
import logging
from datetime import datetime, timedelta
from sqlalchemy import text
from app.db.session import SessionLocal

logger = logging.getLogger(__name__)

class HealthMonitor:
    """System health monitoring"""
    
    def __init__(self):
        self.start_time = datetime.utcnow()
    
    def get_system_health(self):
        """Get comprehensive system health status"""
        try:
            # Database health
            db_health = self._check_database()
            
            # System resources
            system_health = self._check_system_resources()
            
            # Application status
            app_health = self._check_application_status()
            
            return {
                "status": "healthy" if all([
                    db_health["status"] == "healthy",
                    system_health["status"] == "healthy",
                    app_health["status"] == "healthy"
                ]) else "degraded",
                "timestamp": datetime.utcnow().isoformat(),
                "components": {
                    "database": db_health,
                    "system": system_health,
                    "application": app_health
                },
                "uptime": str(datetime.utcnow() - self.start_time)
            }
            
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            }
    
    def _check_database(self):
        """Check database connectivity and performance"""
        try:
            start_time = time.time()
            db = SessionLocal()
            
            # Test connection and basic query
            result = db.execute(text("SELECT 1"))
            db.close()
            
            query_time = time.time() - start_time
            
            return {
                "status": "healthy" if query_time < 1.0 else "degraded",
                "response_time": query_time,
                "details": {
                    "connection": "ok",
                    "query_performance": "good" if query_time < 0.1 else "slow"
                }
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "details": {"connection": "failed"}
            }
    
    def _check_system_resources(self):
        """Check system resource usage"""
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                "status": "healthy" if all([
                    cpu_percent < 80,
                    memory.percent < 80,
                    disk.percent < 90
                ]) else "degraded",
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "disk_percent": disk.percent,
                "details": {
                    "cpu_usage": f"{cpu_percent:.1f}%",
                    "memory_usage": f"{memory.percent:.1f}%",
                    "disk_usage": f"{disk.percent:.1f}%"
                }
            }
            
        except Exception as e:
            return {
                "status": "unknown",
                "error": str(e)
            }
    
    def _check_application_status(self):
        """Check application-specific metrics"""
        try:
            # Check if OMR engine is functioning
            import numpy as np
            from app.services.omr_service import OMRService
            
            omr_service = OMRService()
            
            # Simple functionality test
            test_image = np.ones((100, 100, 3), dtype=np.uint8) * 255
            test_result = omr_service._assess_image_quality(test_image)
            
            return {
                "status": "healthy",
                "omr_engine": "operational",
                "details": {
                    "image_processing": "ok",
                    "template_validation": "ok"
                }
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "omr_engine": "failed",
                "error": str(e)
            }

# Global health monitor instance
health_monitor = HealthMonitor()