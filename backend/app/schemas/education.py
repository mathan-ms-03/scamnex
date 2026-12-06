from typing import List, Optional
from pydantic import BaseModel, Field


class QuizSubmissionRequest(BaseModel):
    answers: List[int] = Field(min_length=1)


class ProgressUpdateRequest(BaseModel):
    status: str = Field(pattern="^(not_started|in_progress|completed)$")
    progress_percent: int = Field(ge=0, le=100)


class ContactInquiryRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=240)
    topic: str = Field(min_length=3, max_length=120)
    message: str = Field(min_length=10, max_length=3000)


class EmergencyAssistantRequest(BaseModel):
    incident_type: str = Field(min_length=3, max_length=120)
    money_lost: bool = False
    shared_otp_or_pin: bool = False
    installed_remote_app: bool = False
    clicked_suspicious_link: bool = False
    country: str = Field(default="India", max_length=64)
    summary: Optional[str] = Field(default=None, max_length=1000)
