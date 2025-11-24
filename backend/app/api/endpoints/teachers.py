from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.schemas.teacher import TeacherResponse, TeacherCreate, TeacherUpdate
from app.core.auth import get_current_teacher
from app import crud
from app.models.main import Teacher

router = APIRouter()

@router.get("/", response_model=List[TeacherResponse])
def read_teachers(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    teachers = crud.teacher_crud.get_teachers(db, skip=skip, limit=limit)
    return teachers

@router.get("/me", response_model=TeacherResponse)
def read_teacher_me(current_teacher: Teacher = Depends(get_current_teacher)):
    return current_teacher

@router.get("/{teacher_id}", response_model=TeacherResponse)
def read_teacher(
    teacher_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    teacher = crud.teacher_crud.get_teacher(db, teacher_id=teacher_id)
    if teacher is None:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher

@router.put("/{teacher_id}", response_model=TeacherResponse)
def update_teacher(
    teacher_id: int,
    teacher_update: TeacherUpdate,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    teacher = crud.teacher_crud.update_teacher(db, teacher_id=teacher_id, teacher_update=teacher_update)
    if teacher is None:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher