import os
from typing import List, Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Project settings
    PROJECT_NAME: str = "OMR Grading Pro"
    DESCRIPTION: str = "Professional OMR Grading System API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Database
    DATABASE_URL: str = "sqlite:///./data/omr_grading.db"
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8080",
    ]
    
    # File paths
    UPLOAD_DIR: str = "data/uploads"
    TEMPLATE_DIR: str = "data/templates"
    EXPORT_DIR: str = "data/exports"
    
    # OMR Settings
    OMR_ENGINE_THREADS: int = 4
    OMR_CONFIDENCE_THRESHOLD: float = 0.7
    
    # Application settings
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/jpg"]
    ALLOWED_PDF_TYPES: List[str] = ["application/pdf"]
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()