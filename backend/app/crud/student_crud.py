from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.main import Student
from app.schemas.student import StudentCreate, StudentUpdate

def get_student(db: Session, student_id: int) -> Optional[Student]:
    return db.query(Student).filter(Student.id == student_id).first()

def get_student_by_uid(db: Session, student_uid: str) -> Optional[Student]:
    return db.query(Student).filter(Student.student_uid == student_uid).first()

def get_students_by_class(db: Session, class_id: int, skip: int = 0, limit: int = 100) -> List[Student]:
    return db.query(Student).filter(Student.class_id == class_id).offset(skip).limit(limit).all()

def get_all_students(db: Session, skip: int = 0, limit: int = 100) -> List[Student]:
    return db.query(Student).offset(skip).limit(limit).all()

def create_student(db: Session, student: StudentCreate) -> Student:
    db_student = Student(**student.dict())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

def create_students_bulk(db: Session, students: List[StudentCreate]) -> List[Student]:
    db_students = [Student(**student.dict()) for student in students]
    db.add_all(db_students)
    db.commit()
    for student in db_students:
        db.refresh(student)
    return db_students

def update_student(db: Session, student_id: int, student_update: StudentUpdate) -> Optional[Student]:
    db_student = get_student(db, student_id)
    if db_student:
        update_data = student_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_student, field, value)
        db.commit()
        db.refresh(db_student)
    return db_student

def delete_student(db: Session, student_id: int) -> bool:
    db_student = get_student(db, student_id)
    if db_student:
        db.delete(db_student)
        db.commit()
        return True
    return False