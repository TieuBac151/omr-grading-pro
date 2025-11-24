from pydantic import BaseModel
from typing import Optional

class LoginRequest(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    teacher_id: int

class TokenData(BaseModel):
    teacher_id: Optional[int] = None
    email: Optional[str] = None