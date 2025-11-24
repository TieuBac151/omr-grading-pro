from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime

class GradingRequest(BaseModel):
    exam_id: int
    file_paths: List[str]
    file_type: str  # 'image', 'pdf', 'mobile'

class GradingResponse(BaseModel):
    task_id: str
    status: str
    progress: int
    results: Optional[List[Dict[str, Any]]] = None
    error_message: Optional[str] = None

class QueueItemResponse(BaseModel):
    id: int
    task_id: str
    file_type: str
    status: str
    progress: int
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True