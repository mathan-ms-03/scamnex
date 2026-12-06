from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class UniversalScanRequest(BaseModel):
    content: str = Field(min_length=2, max_length=25000)
    submitted_type: str = Field(
        default="universal",
        pattern="^(universal|url|message|email|image|qr|social_message|job_offer|payment_request)$",
    )
    language: str = Field(default="en", pattern="^(en|ta|tanglish|hi)$")
    allow_external_lookup: bool = Field(default=False)
    store_evidence: bool = Field(default=True)
    source_platform: Optional[str] = Field(default=None, max_length=64)


class UrlScanRequest(BaseModel):
    url: str = Field(min_length=3, max_length=4096)
    language: str = Field(default="en", pattern="^(en|ta|tanglish|hi)$")
    allow_external_lookup: bool = Field(default=False)
    store_evidence: bool = Field(default=True)


class MessageScanRequest(BaseModel):
    message: str = Field(min_length=3, max_length=25000)
    platform: str = Field(default="whatsapp", max_length=64)
    language: str = Field(default="en", pattern="^(en|ta|tanglish|hi)$")
    allow_external_lookup: bool = Field(default=False)
    store_evidence: bool = Field(default=True)


class EmailScanRequest(BaseModel):
    raw_email_or_body: str = Field(min_length=5, max_length=40000)
    sender_address: Optional[str] = Field(default=None, max_length=320)
    sender_display_name: Optional[str] = Field(default=None, max_length=200)
    reply_to: Optional[str] = Field(default=None, max_length=320)
    subject: Optional[str] = Field(default=None, max_length=500)
    headers_text: Optional[str] = Field(default=None, max_length=20000)
    attachment_names: List[str] = Field(default_factory=list)
    language: str = Field(default="en", pattern="^(en|ta|tanglish|hi)$")
    allow_external_lookup: bool = Field(default=False)
    store_evidence: bool = Field(default=True)


class QrPayloadScanRequest(BaseModel):
    payload: str = Field(min_length=2, max_length=8000)
    language: str = Field(default="en", pattern="^(en|ta|tanglish|hi)$")
    allow_external_lookup: bool = Field(default=False)
    store_evidence: bool = Field(default=True)


class EvidenceItem(BaseModel):
    indicator_code: str
    title: str
    severity: str
    category: str
    observed_value: Optional[str] = None
    why_it_matters: str
    source_engine: str
    is_verified_signal: bool = True


class StoryboardStep(BaseModel):
    step: int
    stage: str
    description: str
    evidence_link: Optional[str] = None


class SourceCheckRecord(BaseModel):
    source: str
    status: str  # executed | unavailable | skipped_no_consent | demo_mode | blocked_ssrf
    checked_at: str
    detail: str
    is_live_intelligence: bool = False


class PipelineStepRecord(BaseModel):
    step_number: int
    name: str
    status: str
    summary: str


class ScanInvestigationResponse(BaseModel):
    scan_id: str
    submitted_type: str
    detected_type: str
    input_preview: str
    verdict: str
    risk_score: int
    confidence_level: str
    scam_category: str
    summary_explanation: str
    localized_explanation: Optional[str] = None
    evidence: List[EvidenceItem]
    attack_storyboard: List[StoryboardStep]
    recommended_actions: List[str]
    safety_education: Dict[str, Any]
    pipeline_steps: List[PipelineStepRecord]
    source_transparency: List[SourceCheckRecord]
    extracted_metadata: Dict[str, Any]
    analysis_mode: str
    is_saved: bool = False
    is_false_positive_flagged: bool = False
    created_at: datetime


class SaveInvestigationRequest(BaseModel):
    custom_title: Optional[str] = Field(default=None, max_length=200)
    analyst_notes: Optional[str] = Field(default=None, max_length=2000)
    tags: List[str] = Field(default_factory=list)


class FalsePositiveFeedbackRequest(BaseModel):
    reason: str = Field(min_length=5, max_length=1500)
