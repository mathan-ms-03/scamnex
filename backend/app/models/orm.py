import uuid
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="user", index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    profile: Mapped[Optional["UserProfile"]] = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    scan_requests: Mapped[List["ScanRequest"]] = relationship("ScanRequest", back_populates="user")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(24), nullable=False, default="en")
    theme_preference: Mapped[str] = mapped_column(String(16), nullable=False, default="dark")
    allow_external_lookup: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    store_scan_content: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    retention_days: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    safety_checklist: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    awareness_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship("User", back_populates="profile")


class ScanRequest(Base):
    __tablename__ = "scan_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    submitted_type: Mapped[str] = mapped_column(String(32), nullable=False)
    detected_type: Mapped[str] = mapped_column(String(32), nullable=False)
    input_preview: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    input_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    raw_content_encrypted: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    language_requested: Mapped[str] = mapped_column(String(24), nullable=False, default="en")
    external_lookup_consented: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    store_evidence_consented: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="completed")
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (Index("idx_scan_req_user_created", "user_id", "created_at"),)

    user: Mapped[Optional["User"]] = relationship("User", back_populates="scan_requests")
    result: Mapped[Optional["ScanResult"]] = relationship("ScanResult", back_populates="scan_request", uselist=False, cascade="all, delete-orphan")


class ScanResult(Base):
    __tablename__ = "scan_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    scan_request_id: Mapped[str] = mapped_column(String(36), ForeignKey("scan_requests.id", ondelete="CASCADE"), unique=True, nullable=False)
    verdict: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    risk_score: Mapped[int] = mapped_column(Integer, nullable=False)
    confidence_level: Mapped[str] = mapped_column(String(16), nullable=False)
    scam_category: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    summary_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    localized_explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    attack_storyboard: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    recommended_actions: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    safety_education: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    pipeline_steps: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    source_transparency: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    extracted_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    analysis_mode: Mapped[str] = mapped_column(String(32), nullable=False, default="hybrid_rule_ai")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    scan_request: Mapped["ScanRequest"] = relationship("ScanRequest", back_populates="result")
    evidences: Mapped[List["ScanEvidence"]] = relationship("ScanEvidence", back_populates="scan_result", cascade="all, delete-orphan")


class ScanEvidence(Base):
    __tablename__ = "scan_evidence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    scan_result_id: Mapped[str] = mapped_column(String(36), ForeignKey("scan_results.id", ondelete="CASCADE"), nullable=False, index=True)
    indicator_code: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    severity: Mapped[str] = mapped_column(String(16), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    observed_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    why_it_matters: Mapped[str] = mapped_column(Text, nullable=False)
    source_engine: Mapped[str] = mapped_column(String(64), nullable=False)
    is_verified_signal: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    scan_result: Mapped["ScanResult"] = relationship("ScanResult", back_populates="evidences")


class ThreatSource(Base):
    __tablename__ = "threat_sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    source_type: Mapped[str] = mapped_column(String(32), nullable=False)
    base_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)


class ScamCampaign(Base):
    __tablename__ = "scam_campaigns"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    scam_category: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    impersonated_brand: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    region_focus: Mapped[str] = mapped_column(String(64), nullable=False, default="India")
    description: Mapped[str] = mapped_column(Text, nullable=False)
    message_pattern: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    verification_status: Mapped[str] = mapped_column(String(40), nullable=False, default="independently_verified")
    severity: Mapped[str] = mapped_column(String(16), nullable=False, default="high")
    is_demo_data: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    first_observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    last_observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)


class ThreatIndicator(Base):
    __tablename__ = "threat_indicators"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    indicator_type: Mapped[str] = mapped_column(String(32), nullable=False)
    normalized_value: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    display_value: Mapped[str] = mapped_column(String(512), nullable=False)
    scam_category: Mapped[str] = mapped_column(String(120), nullable=False)
    campaign_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("scam_campaigns.id", ondelete="SET NULL"), nullable=True)
    source_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("threat_sources.id", ondelete="SET NULL"), nullable=True)
    verification_status: Mapped[str] = mapped_column(String(40), nullable=False, default="under_review")
    confidence: Mapped[str] = mapped_column(String(16), nullable=False, default="Medium")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_demo_data: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (UniqueConstraint("indicator_type", "normalized_value", name="uq_threat_indicator_type_val"),)


class ThreatReport(Base):
    __tablename__ = "threat_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    reporter_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    threat_category: Mapped[str] = mapped_column(String(120), nullable=False)
    indicator_type: Mapped[str] = mapped_column(String(32), nullable=False, default="url")
    submitted_identifier: Mapped[str] = mapped_column(Text, nullable=False)
    masked_identifier: Mapped[str] = mapped_column(Text, nullable=False)
    identifier_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    supporting_evidence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    screenshot_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    observed_date: Mapped[date] = mapped_column(Date, nullable=False)
    duplicate_of_report_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("threat_reports.id", ondelete="SET NULL"), nullable=True)
    duplicate_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    verification_status: Mapped[str] = mapped_column(String(40), nullable=False, default="user_reported", index=True)
    moderator_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    moderator_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)


class SavedInvestigation(Base):
    __tablename__ = "saved_investigations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    scan_request_id: Mapped[str] = mapped_column(String(36), ForeignKey("scan_requests.id", ondelete="CASCADE"), nullable=False)
    custom_title: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    analyst_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    is_false_positive_flagged: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    false_positive_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (UniqueConstraint("user_id", "scan_request_id", name="uq_saved_user_scan"),)


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    notification_type: Mapped[str] = mapped_column(String(32), nullable=False, default="security")
    link_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)


class EducationModule(Base):
    __tablename__ = "education_modules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(24), nullable=False)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_ta: Mapped[str] = mapped_column(String(200), nullable=False)
    summary_en: Mapped[str] = mapped_column(Text, nullable=False)
    summary_ta: Mapped[str] = mapped_column(Text, nullable=False)
    content_en: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    content_ta: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    questions: Mapped[List["QuizQuestion"]] = relationship("QuizQuestion", back_populates="module", cascade="all, delete-orphan")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    module_id: Mapped[str] = mapped_column(String(36), ForeignKey("education_modules.id", ondelete="CASCADE"), nullable=False)
    question_en: Mapped[str] = mapped_column(Text, nullable=False)
    question_ta: Mapped[str] = mapped_column(Text, nullable=False)
    options_en: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    options_ta: Mapped[List[str]] = mapped_column(JSON, nullable=False)
    correct_option_index: Mapped[int] = mapped_column(Integer, nullable=False)
    explanation_en: Mapped[str] = mapped_column(Text, nullable=False)
    explanation_ta: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    module: Mapped["EducationModule"] = relationship("EducationModule", back_populates="questions")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    module_id: Mapped[str] = mapped_column(String(36), ForeignKey("education_modules.id", ondelete="CASCADE"), nullable=False)
    score_percent: Mapped[int] = mapped_column(Integer, nullable=False)
    answers: Mapped[List[int]] = mapped_column(JSON, nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)


class UserLearningProgress(Base):
    __tablename__ = "user_learning_progress"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    module_id: Mapped[str] = mapped_column(String(36), ForeignKey("education_modules.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="not_started")
    progress_percent: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (UniqueConstraint("user_id", "module_id", name="uq_user_module_progress"),)


class AdminAuditLog(Base):
    __tablename__ = "admin_audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    actor_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    actor_role: Mapped[str] = mapped_column(String(32), nullable=False)
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    target_type: Mapped[str] = mapped_column(String(64), nullable=False)
    target_id: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    details: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    ip_address: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)


class ApiIntegrationLog(Base):
    __tablename__ = "api_integration_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    provider_name: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    endpoint_action: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    http_status: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error_summary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)


class DetectionRule(Base):
    """Configurable rule definitions managed via the Admin Detection Rules panel."""
    __tablename__ = "detection_rules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    severity: Mapped[str] = mapped_column(String(16), nullable=False, default="medium")
    weight: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    pattern_summary: Mapped[str] = mapped_column(Text, nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)
