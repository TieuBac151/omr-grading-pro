from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.core.config import settings
from app.core.logging_config import setup_logging
from app.core.error_handlers import global_exception_handler, log_request_middleware
from app.api import api_router
from app.db.session import SessionLocal, engine
from app.models.main import Base

# Setup logging first
setup_logging()

# Create tables
Base.metadata.create_all(bind=engine)

# Create necessary directories
os.makedirs("data/uploads", exist_ok=True)
os.makedirs("data/templates", exist_ok=True)
os.makedirs("data/exports", exist_ok=True)
os.makedirs("logs", exist_ok=True)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.DESCRIPTION,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Add middleware and exception handlers
app.middleware("http")(log_request_middleware)
app.add_exception_handler(Exception, global_exception_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/uploads", StaticFiles(directory="data/uploads"), name="uploads")
app.mount("/exports", StaticFiles(directory="data/exports"), name="exports")

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def read_root():
    return {
        "message": "Welcome to OMR Grading Pro API",
        "version": settings.VERSION,
        "docs": "/api/v1/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": "2024-01-15T10:30:00Z"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )