from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.schemas.class_schema import ClassCreate, ClassUpdate, ClassResponse, ClassWithStudents
from app.core.auth import get_current_teacher
from app import crud
from app.models.main import Teacher, Class, Student

router = APIRouter()

@router.get("/", response_model=List[ClassResponse])
def read_classes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    classes = crud.class_crud.get_classes_by_teacher(db, teacher_id=current_teacher.id, skip=skip, limit=limit)
    return classes

@router.get("/{class_id}", response_model=ClassWithStudents)
def read_class(
    class_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    class_ = crud.class_crud.get_class(db, class_id=class_id)
    if class_ is None:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Verify the class belongs to the current teacher
    if class_.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this class")
    
    # Get students for this class
    students = db.query(Student).filter(Student.class_id == class_id).all()
    
    response_data = ClassWithStudents(
        **class_.__dict__,
        students=students,
        teacher_name=current_teacher.name
    )
    
    return response_data

@router.post("/", response_model=ClassResponse)
def create_class(
    class_data: ClassCreate,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    # Ensure the class is created for the current teacher
    class_data.teacher_id = current_teacher.id
    
    # Check if class name already exists for this teacher
    existing_class = db.query(Class).filter(
        Class.name == class_data.name,
        Class.teacher_id == current_teacher.id,
        Class.academic_year == class_data.academic_year
    ).first()
    
    if existing_class:
        raise HTTPException(status_code=400, detail="Class with this name already exists for the academic year")
    
    return crud.class_crud.create_class(db, class_data)

@router.put("/{class_id}", response_model=ClassResponse)
def update_class(
    class_id: int,
    class_update: ClassUpdate,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    class_ = crud.class_crud.get_class(db, class_id=class_id)
    if class_ is None:
        raise HTTPException(status_code=404, detail="Class not found")
    
    if class_.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this class")
    
    return crud.class_crud.update_class(db, class_id=class_id, class_update=class_update)

@router.delete("/{class_id}")
def delete_class(
    class_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    class_ = crud.class_crud.get_class(db, class_id=class_id)
    if class_ is None:
        raise HTTPException(status_code=404, detail="Class not found")
    
    if class_.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this class")
    
    # Check if class has students
    student_count = db.query(Student).filter(Student.class_id == class_id).count()
    if student_count > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot delete class with {student_count} students. Remove students first."
        )
    
    success = crud.class_crud.delete_class(db, class_id=class_id)
    if not success:
        raise HTTPException(status_code=404, detail="Class not found")
    
    return {"message": "Class deleted successfully"}