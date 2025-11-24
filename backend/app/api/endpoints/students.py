from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
import io

from app.db.session import get_db
from app.schemas.student import StudentResponse, StudentCreate, StudentUpdate, StudentImport
from app.core.auth import get_current_teacher
from app import crud
from app.models.main import Teacher, Student, Class

router = APIRouter()

@router.get("/", response_model=List[StudentResponse])
def read_students(
    class_id: int = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    if class_id:
        students = crud.student_crud.get_students_by_class(db, class_id=class_id, skip=skip, limit=limit)
    else:
        students = crud.student_crud.get_all_students(db, skip=skip, limit=limit)
    return students

@router.post("/", response_model=StudentResponse)
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    # Check if class exists and belongs to teacher
    class_ = db.query(Class).filter(Class.id == student.class_id, Class.teacher_id == current_teacher.id).first()
    if not class_:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Check if student UID already exists
    existing_student = crud.student_crud.get_student_by_uid(db, student.student_uid)
    if existing_student:
        raise HTTPException(status_code=400, detail="Student UID already exists")
    
    return crud.student_crud.create_student(db, student)

@router.post("/import-excel", response_model=dict)
async def import_students_excel(
    file: UploadFile = File(...),
    class_id: int = None,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="File must be Excel format")
    
    # Verify class belongs to teacher
    if class_id:
        class_ = db.query(Class).filter(Class.id == class_id, Class.teacher_id == current_teacher.id).first()
        if not class_:
            raise HTTPException(status_code=404, detail="Class not found")
    
    try:
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
        
        # Validate required columns
        required_columns = ['student_uid', 'name', 'student_code']
        if not all(col in df.columns for col in required_columns):
            raise HTTPException(
                status_code=400, 
                detail=f"Excel file must contain columns: {', '.join(required_columns)}"
            )
        
        students_created = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Check if student already exists
                existing = crud.student_crud.get_student_by_uid(db, row['student_uid'])
                if existing:
                    errors.append(f"Row {index + 2}: Student UID {row['student_uid']} already exists")
                    continue
                
                student_data = StudentCreate(
                    student_uid=row['student_uid'],
                    name=row['name'],
                    student_code=row['student_code'],
                    email=row.get('email'),
                    class_id=class_id or row.get('class_id')
                )
                
                crud.student_crud.create_student(db, student_data)
                students_created += 1
                
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
        
        return {
            "message": f"Imported {students_created} students successfully",
            "errors": errors,
            "total_processed": len(df)
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing Excel file: {str(e)}")

@router.get("/export-excel")
def export_students_excel(
    class_id: int = None,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    # Implementation for Excel export
    pass

@router.put("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    student_update: StudentUpdate,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    student = crud.student_crud.update_student(db, student_id=student_id, student_update=student_update)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    success = crud.student_crud.delete_student(db, student_id=student_id)
    if not success:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted successfully"}