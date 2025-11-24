from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import uuid
import os
from datetime import datetime

from app.db.session import get_db
from app.schemas.grading import GradingRequest, GradingResponse, QueueItemResponse
from app.core.auth import get_current_teacher
from app.models.main import Teacher, GradingQueue, Exam
from app.services.omr_service import OMRService

router = APIRouter()
omr_service = OMRService()

@router.post("/from-image", response_model=GradingResponse)
async def grade_from_images(
    files: List[UploadFile] = File(...),
    exam_id: int = None,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher),
    background_tasks: BackgroundTasks = None
):
    # Validate exam exists and belongs to teacher
    if exam_id:
        exam = db.query(Exam).filter(Exam.id == exam_id, Exam.teacher_id == current_teacher.id).first()
        if not exam:
            raise HTTPException(status_code=404, detail="Exam not found")
    
    # Save uploaded files
    saved_paths = []
    for file in files:
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="All files must be images")
        
        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        save_path = os.path.join("data/uploads", unique_filename)
        
        # Save file
        with open(save_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        saved_paths.append(save_path)
    
    # Create grading task
    task_id = str(uuid.uuid4())
    grading_task = GradingQueue(
        task_id=task_id,
        file_path=','.join(saved_paths),
        file_type='image',
        teacher_id=current_teacher.id,
        status='pending'
    )
    db.add(grading_task)
    db.commit()
    
    # Process in background
    if background_tasks:
        background_tasks.add_task(process_grading_task, db, task_id, saved_paths, exam_id)
    
    return GradingResponse(
        task_id=task_id,
        status='processing',
        progress=0
    )

@router.post("/from-pdf", response_model=GradingResponse)
async def grade_from_pdf(
    file: UploadFile = File(...),
    exam_id: int = None,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher),
    background_tasks: BackgroundTasks = None
):
    if not file.content_type == 'application/pdf':
        raise HTTPException(status_code=400, detail="File must be PDF")
    
    # Validate exam
    if exam_id:
        exam = db.query(Exam).filter(Exam.id == exam_id, Exam.teacher_id == current_teacher.id).first()
        if not exam:
            raise HTTPException(status_code=404, detail="Exam not found")
    
    # Save PDF file
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    save_path = os.path.join("data/uploads", unique_filename)
    
    with open(save_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Create grading task
    task_id = str(uuid.uuid4())
    grading_task = GradingQueue(
        task_id=task_id,
        file_path=save_path,
        file_type='pdf',
        teacher_id=current_teacher.id,
        status='pending'
    )
    db.add(grading_task)
    db.commit()
    
    # Process in background
    if background_tasks:
        background_tasks.add_task(process_pdf_task, db, task_id, save_path, exam_id)
    
    return GradingResponse(
        task_id=task_id,
        status='processing',
        progress=0
    )

@router.get("/queue", response_model=List[QueueItemResponse])
def get_grading_queue(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    queue_items = db.query(GradingQueue).filter(
        GradingQueue.teacher_id == current_teacher.id
    ).order_by(
        GradingQueue.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return queue_items

@router.get("/queue/{task_id}", response_model=GradingResponse)
def get_grading_status(
    task_id: str,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    task = db.query(GradingQueue).filter(
        GradingQueue.task_id == task_id,
        GradingQueue.teacher_id == current_teacher.id
    ).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return GradingResponse(
        task_id=task.task_id,
        status=task.status,
        progress=task.progress,
        results=task.result_data,
        error_message=task.error_message
    )

# Background task functions
async def process_grading_task(db: Session, task_id: str, image_paths: List[str], exam_id: int = None):
    try:
        task = db.query(GradingQueue).filter(GradingQueue.task_id == task_id).first()
        if not task:
            return
        
        task.status = 'processing'
        task.started_at = datetime.utcnow()
        db.commit()
        
        results = []
        total_images = len(image_paths)
        
        for i, image_path in enumerate(image_paths):
            # Update progress
            progress = int((i / total_images) * 100)
            task.progress = progress
            db.commit()
            
            try:
                # Process image with OMR
                if exam_id:
                    exam = db.query(Exam).filter(Exam.id == exam_id).first()
                    template_config = exam.template.config
                    answer_key = exam.answer_key
                else:
                    # Auto-detect template and answer key
                    template_config = None
                    answer_key = None
                
                result = omr_service.process_exam_sheet(image_path, template_config)
                
                if result['success']:
                    # Calculate score if answer key is available
                    if answer_key and result['answers']:
                        score = calculate_score(result['answers'], answer_key)
                        result['score'] = score
                    
                    results.append(result)
                
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'file_path': image_path
                })
        
        # Update task with results
        task.status = 'completed'
        task.progress = 100
        task.result_data = results
        task.completed_at = datetime.utcnow()
        db.commit()
        
    except Exception as e:
        task = db.query(GradingQueue).filter(GradingQueue.task_id == task_id).first()
        if task:
            task.status = 'failed'
            task.error_message = str(e)
            db.commit()

async def process_pdf_task(db: Session, task_id: str, pdf_path: str, exam_id: int = None):
    # PDF processing implementation
    pass

def calculate_score(answers: dict, answer_key: dict) -> float:
    correct = 0
    total = len(answer_key)
    
    for question, correct_answer in answer_key.items():
        if str(question) in answers and answers[str(question)] == correct_answer:
            correct += 1
    
    return (correct / total) * 10 if total > 0 else 0