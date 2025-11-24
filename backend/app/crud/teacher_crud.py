from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.main import Teacher
from app.schemas.teacher import TeacherCreate, TeacherUpdate
from app.core.auth import get_password_hash

def get_teacher(db: Session, teacher_id: int) -> Optional[Teacher]:
    return db.query(Teacher).filter(Teacher.id == teacher_id).first()

def get_teacher_by_email(db: Session, email: str) -> Optional[Teacher]:
    return db.query(Teacher).filter(Teacher.email == email).first()

def get_teacher_by_uid(db: Session, teacher_uid: str) -> Optional[Teacher]:
    return db.query(Teacher).filter(Teacher.teacher_uid == teacher_uid).first()

def get_teachers(db: Session, skip: int = 0, limit: int = 100) -> List[Teacher]:
    return db.query(Teacher).offset(skip).limit(limit).all()

def create_teacher(db: Session, teacher: TeacherCreate) -> Teacher:
    hashed_password = get_password_hash(teacher.password)
    db_teacher = Teacher(
        teacher_uid=teacher.teacher_uid,
        name=teacher.name,
        email=teacher.email,
        hashed_password=hashed_password,
        school_id=teacher.school_id
    )
    db.add(db_teacher)
    db.commit()
    db.refresh(db_teacher)
    return db_teacher

def update_teacher(db: Session, teacher_id: int, teacher_update: TeacherUpdate) -> Optional[Teacher]:
    db_teacher = get_teacher(db, teacher_id)
    if db_teacher:
        update_data = teacher_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_teacher, field, value)
        db.commit()
        db.refresh(db_teacher)
    return db_teacher

def delete_teacher(db: Session, teacher_id: int) -> bool:
    db_teacher = get_teacher(db, teacher_id)
    if db_teacher:
        db.delete(db_teacher)
        db.commit()
        return True
    return False