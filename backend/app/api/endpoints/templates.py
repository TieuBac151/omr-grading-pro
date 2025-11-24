from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import json

from app.db.session import get_db
from app.schemas.template import TemplateCreate, TemplateUpdate, TemplateResponse, TemplateWithExams
from app.core.auth import get_current_teacher
from app import crud
from app.models.main import Teacher, ExamTemplate, Exam

router = APIRouter()

@router.get("/", response_model=List[TemplateResponse])
def read_templates(
    include_public: bool = False,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    # Get teacher's templates
    templates = crud.template_crud.get_templates_by_teacher(
        db, teacher_id=current_teacher.id, skip=skip, limit=limit
    )
    
    # Include public templates if requested
    if include_public:
        public_templates = db.query(ExamTemplate).filter(
            ExamTemplate.is_public == True,
            ExamTemplate.teacher_id != current_teacher.id
        ).offset(skip).limit(limit).all()
        templates.extend(public_templates)
    
    return templates

@router.get("/standard", response_model=List[TemplateResponse])
def get_standard_templates(db: Session = Depends(get_db)):
    """Get all standard templates (20, 40, 50, 60, 100 questions)"""
    standard_templates = db.query(ExamTemplate).filter(ExamTemplate.is_standard == True).all()
    return standard_templates

@router.get("/{template_id}", response_model=TemplateWithExams)
def read_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    template = crud.template_crud.get_template(db, template_id=template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Check if template is public or belongs to teacher
    if not template.is_public and template.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this template")
    
    # Get exams using this template
    exams = db.query(Exam).filter(Exam.template_id == template_id).all()
    
    response_data = TemplateWithExams(
        **template.__dict__,
        exams=exams
    )
    
    return response_data

@router.post("/", response_model=TemplateResponse)
def create_template(
    template_data: TemplateCreate,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    # Set teacher_id to current teacher
    template_data.teacher_id = current_teacher.id
    
    # Validate template configuration
    if not self._validate_template_config(template_data.config):
        raise HTTPException(status_code=400, detail="Invalid template configuration")
    
    return crud.template_crud.create_template(db, template_data)

@router.post("/standard/{question_count}", response_model=TemplateResponse)
def create_standard_template(
    question_count: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Create a standard template with specified number of questions"""
    valid_counts = [20, 40, 50, 60, 100]
    if question_count not in valid_counts:
        raise HTTPException(
            status_code=400, 
            detail=f"Question count must be one of: {valid_counts}"
        )
    
    # Generate standard template configuration
    template_config = self._generate_standard_template_config(question_count)
    
    template_data = TemplateCreate(
        name=f"Standard Template - {question_count} Questions",
        template_uid=f"std_{question_count}",
        config=template_config,
        is_public=False,
        is_standard=True,
        teacher_id=current_teacher.id
    )
    
    return crud.template_crud.create_template(db, template_data)

@router.put("/{template_id}", response_model=TemplateResponse)
def update_template(
    template_id: int,
    template_update: TemplateUpdate,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    template = crud.template_crud.get_template(db, template_id=template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found")
    
    if template.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this template")
    
    # If updating config, validate it
    if template_update.config and not self._validate_template_config(template_update.config):
        raise HTTPException(status_code=400, detail="Invalid template configuration")
    
    return crud.template_crud.update_template(db, template_id=template_id, template_update=template_update)

@router.delete("/{template_id}")
def delete_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    template = crud.template_crud.get_template(db, template_id=template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Template not found")
    
    if template.teacher_id != current_teacher.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this template")
    
    # Check if template is used in any exams
    exam_count = db.query(Exam).filter(Exam.template_id == template_id).count()
    if exam_count > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot delete template used in {exam_count} exams"
        )
    
    success = crud.template_crud.delete_template(db, template_id=template_id)
    if not success:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return {"message": "Template deleted successfully"}

def _validate_template_config(self, config: dict) -> bool:
    """Validate template configuration"""
    required_fields = ['width', 'height', 'bubbles']
    if not all(field in config for field in required_fields):
        return False
    
    # Validate bubbles configuration
    bubbles = config.get('bubbles', [])
    for bubble in bubbles:
        if not all(key in bubble for key in ['question', 'choice', 'bbox']):
            return False
    
    return True

def _generate_standard_template_config(self, question_count: int) -> dict:
    """Generate configuration for standard template"""
    # This is a simplified version - real implementation would calculate positions
    bubbles = []
    
    for i in range(1, question_count + 1):
        for j, choice in enumerate(['A', 'B', 'C', 'D']):
            bubbles.append({
                'question': i,
                'choice': choice,
                'bbox': [50 + j * 60, 100 + i * 30, 20, 20]  # x, y, w, h
            })
    
    return {
        'width': 800,
        'height': 1200,
        'bubbles': bubbles,
        'fiducial_markers': [
            [50, 50], [750, 50], [750, 1150], [50, 1150]
        ]
    }