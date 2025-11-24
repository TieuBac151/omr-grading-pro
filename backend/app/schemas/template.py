from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime

class TemplateBase(BaseModel):
    name: str
    template_uid: str
    config: Dict[str, Any]
    is_public: bool = False
    is_standard: bool = False

class TemplateCreate(TemplateBase):
    teacher_id: int

class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    is_public: Optional[bool] = None
    version: Optional[int] = None

class TemplateResponse(TemplateBase):
    id: int
    teacher_id: int
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TemplateWithExams(TemplateResponse):
    exams: List['ExamResponse'] = []
    teacher_name: Optional[str] = None