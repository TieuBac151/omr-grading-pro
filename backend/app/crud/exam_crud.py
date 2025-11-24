from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from app.models.main import Exam
from app.schemas.exam import ExamCreate, ExamUpdate

def get_exam(db: Session, exam_id: int) -> Optional[Exam]:
    return db.query(Exam).filter(Exam.id == exam_id).first()

def get_exam_by_uid(db: Session, exam_uid: str) -> Optional[Exam]:
    return db.query(Exam).filter(Exam.exam_uid == exam_uid).first()

def get_exams_by_teacher(db: Session, teacher_id: int, skip: int = 0, limit: int = 100) -> List[Exam]:
    return db.query(Exam).filter(Exam.teacher_id == teacher_id).offset(skip).limit(limit).all()

def create_exam(db: Session, exam_data: ExamCreate) -> Exam:
    exam_uid = f"exam_{uuid.uuid4().hex[:8]}"
    db_exam = Exam(
        exam_uid=exam_uid,
        **exam_data.dict()
    )
    db.add(db_exam)
    db.commit()
    db.refresh(db_exam)
    return db_exam

def update_exam(db: Session, exam_id: int, exam_update: ExamUpdate) -> Optional[Exam]:
    db_exam = get_exam(db, exam_id)
    if db_exam:
        update_data = exam_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_exam, field, value)
        db.commit()
        db.refresh(db_exam)
    return db_exam

def delete_exam(db: Session, exam_id: int) -> bool:
    db_exam = get_exam(db, exam_id)
    if db_exam:
        db.delete(db_exam)
        db.commit()
        return True
    return False