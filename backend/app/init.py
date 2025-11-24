from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

def create_application() -> FastAPI:
    app = FastAPI(
        title="OMR Grading Pro API",
        description="Professional OMR Grading System",
        version="1.0.0"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, specify your Electron app URL
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Create necessary directories
    os.makedirs("data/uploads", exist_ok=True)
    os.makedirs("data/templates", exist_ok=True)
    os.makedirs("data/exports", exist_ok=True)
    
    # Mount static files
    app.mount("/uploads", StaticFiles(directory="data/uploads"), name="uploads")
    
    return app

app = create_application()