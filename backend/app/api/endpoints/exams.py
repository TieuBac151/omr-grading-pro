from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from app.db.session import get_db
from app.schemas.exam import ExamCreate, ExamUpdate, ExamResponse, ExamWithResults
from app.core.auth import get_current_teacher
from app import crud
from app.models.main import Teacher, Exam, ExamTemplate, ExamResult, Class, exam_class_association

router = APIRouter()

@router.get("/", response_model=List[ExamResponse])
def read_exams(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    exams = crud.exam_crud.get_exams_by_teacher(db, teacher_id=current_teacher.id, skip=skip, limit=limit)
    return exams

@router.get("/{exam_id}", response_model=ExamWithResults)
def read_exam(
    exam_id: int,
    include_results: bool = True,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    exam = crud.exam_crud.get_exam(db, exam_id=exam_id)
    if exam is None:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    if exam.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this exam")
    
    # Get template information
    template = db.query(ExamTemplate).filter(ExamTemplate.id == exam.template_id).first()
    
    # Get results if requested
    results = []
    if include_results:
        results = db.query(ExamResult).filter(ExamResult.exam_id == exam_id).all()
    
    # Get class names
    class_names = []
    classes = db.query(Class).join(exam_class_association).filter(exam_class_association.c.exam_id == exam_id).all()
    for class_ in classes:
        class_names.append(class_.name)
    
    response_data = ExamWithResults(
        **exam.__dict__,
        results=results,
        template=template,
        class_names=class_names
    )
    
    return response_data

@router.post("/", response_model=ExamResponse)
def create_exam(
    exam_data: ExamCreate,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    # Verify template belongs to teacher
    template = db.query(ExamTemplate).filter(
        ExamTemplate.id == exam_data.template_id,
        ExamTemplate.teacher_id == current_teacher.id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found or access denied")
    
    # Set teacher_id to current teacher
    exam_data.teacher_id = current_teacher.id
    
    return crud.exam_crud.create_exam(db, exam_data)

@router.post("/{exam_id}/assign-classes")
def assign_classes_to_exam(
    exam_id: int,
    class_ids: List[int],
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    exam = crud.exam_crud.get_exam(db, exam_id=exam_id)
    if exam is None:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    if exam.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to modify this exam")
    
    # Verify all classes belong to the teacher
    for class_id in class_ids:
        class_ = db.query(Class).filter(Class.id == class_id, Class.teacher_id == current_teacher.id).first()
        if not class_:
            raise HTTPException(status_code=404, detail=f"Class {class_id} not found or access denied")
    
    # Clear existing associations
    db.execute(exam_class_association.delete().where(exam_class_association.c.exam_id == exam_id))
    
    # Add new associations
    for class_id in class_ids:
        db.execute(exam_class_association.insert().values(exam_id=exam_id, class_id=class_id))
    
    db.commit()
    
    return {"message": f"Assigned {len(class_ids)} classes to exam successfully"}

@router.put("/{exam_id}", response_model=ExamResponse)
def update_exam(
    exam_id: int,
    exam_update: ExamUpdate,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    exam = crud.exam_crud.get_exam(db, exam_id=exam_id)
    if exam is None:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    if exam.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this exam")
    
    return crud.exam_crud.update_exam(db, exam_id=exam_id, exam_update=exam_update)

@router.delete("/{exam_id}")
def delete_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    exam = crud.exam_crud.get_exam(db, exam_id=exam_id)
    if exam is None:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    if exam.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this exam")
    
    # Check if exam has results
    result_count = db.query(ExamResult).filter(ExamResult.exam_id == exam_id).count()
    if result_count > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot delete exam with {result_count} results. Delete results first."
        )
    
    success = crud.exam_crud.delete_exam(db, exam_id=exam_id)
    if not success:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    return {"message": "Exam deleted successfully"}