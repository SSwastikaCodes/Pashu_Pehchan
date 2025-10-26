from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6)


class LoginRequest(BaseModel):
    username_or_email: str
    password: str


class UploadMetadata(BaseModel):
    fileId: str
    filename: str
    contentType: str
    size: int
    uploadedAt: str


class PredictRequest(BaseModel):
    fileId: Optional[str] = None
    url: Optional[str] = None


class PredictResponse(BaseModel):
    labels: List[str]
    confidences: List[float]
    model: dict
    fileId: Optional[str] = None


class HistoryQuery(BaseModel):
    page: int = 1
    pageSize: int = 20
    label: Optional[str] = None
    minConfidence: Optional[float] = None
    startDate: Optional[str] = None
    endDate: Optional[str] = None


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    messageId: str
