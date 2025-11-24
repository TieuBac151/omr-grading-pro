from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.main import Class
from app.schemas.class_schema import ClassCreate, ClassUpdate

def get_class(db: Session, class_id: int) -> Optional[Class]:
    return db.query(Class).filter(Class.id == class_id).first()

def get_classes_by_teacher(db: Session, teacher_id: int, skip: int = 0, limit: int = 100) -> List[Class]:
    return db.query(Class).filter(Class.teacher_id == teacher_id).offset(skip).limit(limit).all()

def get_all_classes(db: Session, skip: int = 0, limit: int = 100) -> List[Class]:
    return db.query(Class).offset(skip).limit(limit).all()

def create_class(db: Session, class_data: ClassCreate) -> Class:
    db_class = Class(**class_data.dict())
    db.add(db_class)
    db.commit()
    db.refresh(db_class)
    return db_class

def update_class(db: Session, class_id: int, class_update: ClassUpdate) -> Optional[Class]:
    db_class = get_class(db, class_id)
    if db_class:
        update_data = class_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_class, field, value)
        db.commit()
        db.refresh(db_class)
    return db_class

def delete_class(db: Session, class_id: int) -> bool:
    db_class = get_class(db, class_id)
    if db_class:
        db.delete(db_class)
        db.commit()
        return True
    return False