from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from datetime import timedelta

from app.core.auth import authenticate_teacher, create_access_token
from app.core.config import settings
from app.db.session import get_db
from app.schemas.auth import LoginRequest, Token
from app import crud

router = APIRouter()
security = HTTPBearer()

@router.post("/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    teacher = authenticate_teacher(db, login_data.email, login_data.password)
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not teacher.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive teacher"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(teacher.id)}, expires_delta=access_token_expires
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "teacher_id": teacher.id
    }

@router.post("/register")
def register(teacher_data: dict, db: Session = Depends(get_db)):
    # Implementation for teacher registration
    pass