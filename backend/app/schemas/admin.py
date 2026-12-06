from typing import Optional
from pydantic import BaseModel, Field


class AdminReportModerateRequest(BaseModel):
    verification_status: str = Field(
        pattern="^(user_reported|under_review|independently_verified|confirmed_authoritative|rejected|false_positive)$"
    )
    moderator_notes: str = Field(min_length=3, max_length=1500)


class AdminUserUpdateRequest(BaseModel):
    role: Optional[str] = Field(default=None, pattern="^(user|moderator|admin)$")
    is_active: Optional[bool] = None


class AdminCampaignCreateRequest(BaseModel):
    title: str = Field(min_length=4, max_length=200)
    scam_category: str = Field(min_length=3, max_length=120)
    impersonated_brand: Optional[str] = Field(default=None, max_length=120)
    region_focus: str = Field(default="India", max_length=64)
    description: str = Field(min_length=10, max_length=2000)
    message_pattern: Optional[str] = Field(default=None, max_length=1000)
    verification_status: str = Field(
        default="independently_verified",
        pattern="^(user_reported|under_review|independently_verified|confirmed_authoritative|demonstration)$",
    )
    severity: str = Field(default="high", pattern="^(low|medium|high|critical)$")


class AdminRuleUpdateRequest(BaseModel):
    weight: Optional[int] = Field(default=None, ge=1, le=50)
    severity: Optional[str] = Field(default=None, pattern="^(info|low|medium|high|critical)$")
    is_enabled: Optional[bool] = None
    pattern_summary: Optional[str] = Field(default=None, max_length=1000)
