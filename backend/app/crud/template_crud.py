from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from app.models.main import ExamTemplate
from app.schemas.template import TemplateCreate, TemplateUpdate

def get_template(db: Session, template_id: int) -> Optional[ExamTemplate]:
    return db.query(ExamTemplate).filter(ExamTemplate.id == template_id).first()

def get_template_by_uid(db: Session, template_uid: str) -> Optional[ExamTemplate]:
    return db.query(ExamTemplate).filter(ExamTemplate.template_uid == template_uid).first()

def get_templates_by_teacher(db: Session, teacher_id: int, skip: int = 0, limit: int = 100) -> List[ExamTemplate]:
    return db.query(ExamTemplate).filter(ExamTemplate.teacher_id == teacher_id).offset(skip).limit(limit).all()

def create_template(db: Session, template_data: TemplateCreate) -> ExamTemplate:
    template_uid = f"tpl_{uuid.uuid4().hex[:8]}"
    db_template = ExamTemplate(
        template_uid=template_uid,
        **template_data.dict()
    )
    db.add(db_template)
    db.commit()
    db.refresh(db_template)
    return db_template

def update_template(db: Session, template_id: int, template_update: TemplateUpdate) -> Optional[ExamTemplate]:
    db_template = get_template(db, template_id)
    if db_template:
        update_data = template_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_template, field, value)
        db.commit()
        db.refresh(db_template)
    return db_template

def delete_template(db: Session, template_id: int) -> bool:
    db_template = get_template(db, template_id)
    if db_template:
        db.delete(db_template)
        db.commit()
        return True
    return False