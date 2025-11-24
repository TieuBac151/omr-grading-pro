from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class ExamBase(BaseModel):
    name: str
    description: Optional[str] = None
    template_id: int
    subject_id: Optional[int] = None
    teacher_id: int
    max_score: float
    passing_score: float = 5.0
    duration_minutes: int = 60
    exam_date: datetime

class ExamCreate(ExamBase):
    answer_key: Dict[str, Any]
    shuffle_config: Optional[Dict[str, Any]] = None

class ExamUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    max_score: Optional[float] = None
    passing_score: Optional[float] = None
    duration_minutes: Optional[int] = None
    exam_date: Optional[datetime] = None

class ExamResponse(ExamBase):
    id: int
    exam_uid: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ExamWithResults(ExamResponse):
    results: List['ExamResultResponse'] = []
    template: Optional['TemplateResponse'] = None
    subject_name: Optional[str] = None
    teacher_name: Optional[str] = None
    class_names: List[str] = []