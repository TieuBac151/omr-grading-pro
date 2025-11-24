from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class StudentBase(BaseModel):
    student_uid: str
    name: str
    student_code: str
    email: Optional[EmailStr] = None
    class_id: int

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    student_code: Optional[str] = None
    email: Optional[EmailStr] = None
    class_id: Optional[int] = None

class StudentResponse(StudentBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class StudentImport(BaseModel):
    students: List[StudentCreate]

class StudentWithResults(StudentResponse):
    exam_results: List['ExamResultResponse'] = []
    class_name: Optional[str] = None