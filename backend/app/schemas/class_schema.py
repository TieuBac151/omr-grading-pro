from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ClassBase(BaseModel):
    name: str
    grade: str
    academic_year: str
    teacher_id: int
    school_id: Optional[int] = None
    subject_id: Optional[int] = None

class ClassCreate(ClassBase):
    pass

class ClassUpdate(BaseModel):
    name: Optional[str] = None
    grade: Optional[str] = None
    academic_year: Optional[str] = None
    teacher_id: Optional[int] = None
    school_id: Optional[int] = None
    subject_id: Optional[int] = None

class ClassResponse(ClassBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ClassWithStudents(ClassResponse):
    students: List['StudentResponse'] = []
    teacher_name: Optional[str] = None
    school_name: Optional[str] = None
    subject_name: Optional[str] = None