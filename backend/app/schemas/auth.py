from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=160)
    preferred_language: str = Field(default="en", pattern="^(en|ta|tanglish|hi)$")


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserProfileSchema(BaseModel):
    preferred_language: str
    theme_preference: str
    allow_external_lookup: bool
    store_scan_content: bool
    retention_days: int
    safety_checklist: Dict[str, Any]
    awareness_score: int


class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    created_at: datetime
    profile: Optional[UserProfileSchema] = None


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=160)
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|ta|tanglish|hi)$")
    theme_preference: Optional[str] = Field(default=None, pattern="^(dark|light)$")
    allow_external_lookup: Optional[bool] = None
    store_scan_content: Optional[bool] = None
    retention_days: Optional[int] = Field(default=None, ge=1, le=365)
    safety_checklist: Optional[Dict[str, bool]] = None
