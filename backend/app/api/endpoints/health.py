from fastapi import APIRouter, Depends
from app.core.health import health_monitor

router = APIRouter()

@router.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    return health_monitor.get_system_health()

@router.get("/health/ready")
async def readiness_probe():
    """Kubernetes-ready readiness probe"""
    health_status = health_monitor.get_system_health()
    
    if health_status["status"] == "healthy":
        return {"status": "ready"}
    else:
        return {"status": "not ready"}, 503

@router.get("/health/live")
async def liveness_probe():
    """Kubernetes-ready liveness probe"""
    return {"status": "alive"}