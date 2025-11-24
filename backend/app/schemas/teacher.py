from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class TeacherBase(BaseModel):
    teacher_uid: str
    name: str
    email: EmailStr
    school_id: Optional[int] = None

class TeacherCreate(TeacherBase):
    password: str

class TeacherUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    school_id: Optional[int] = None
    is_active: Optional[bool] = None

class TeacherResponse(TeacherBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TeacherWithClasses(TeacherResponse):
    classes: List['ClassResponse'] = []
    templates: List['TemplateResponse'] = []