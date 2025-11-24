import os
import uuid
from fastapi import UploadFile, HTTPException
from typing import List
from app.core.config import settings

def save_uploaded_file(file: UploadFile, allowed_types: List[str] = None) -> str:
    """Save uploaded file and return file path"""
    if allowed_types and file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail=f"File type {file.content_type} not allowed")
    
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = generate_unique_filename(file_extension)
    save_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    # Save file
    with open(save_path, "wb") as buffer:
        content = file.file.read()
        buffer.write(content)
    
    return save_path

def generate_unique_filename(extension: str) -> str:
    """Generate unique filename with given extension"""
    return f"{uuid.uuid4().hex}{extension}"

def validate_file_type(file: UploadFile, allowed_types: List[str]) -> bool:
    """Validate file type"""
    return file.content_type in allowed_types