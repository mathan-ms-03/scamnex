from collections import Counter
from datetime import datetime, timezone
import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_admin, require_moderator_or_admin
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import sanitize_text_input
from app.models.orm import (
    AdminAuditLog,
    ApiIntegrationLog,
    DetectionRule,
    Notification,
    SavedInvestigation,
    ScamCampaign,
    ScanRequest,
    ScanResult,
    ThreatReport,
    User,
)
from app.schemas.admin import (
    AdminCampaignCreateRequest,
    AdminReportModerateRequest,
    AdminRuleUpdateRequest,
    AdminUserUpdateRequest,
)

router = APIRouter(prefix="/admin", tags=["Admin Command Center"])
settings = get_settings()


@router.get("/overview")
async def admin_overview(
    current_user: User = Depends(require_moderator_or_admin),
    db: Session = Depends(get_db),
):
    total_users = db.query(User).count()
    total_scans = db.query(ScanRequest).count()
    total_reports = db.query(ThreatReport).count()
    pending_reports = db.query(ThreatReport).filter(ThreatReport.verification_status.in_(["user_reported", "under_review"])).count()
    flagged_fp = db.query(SavedInvestigation).filter(SavedInvestigation.is_false_positive_flagged.is_(True)).count()

    results = db.query(ScanResult).all()
    cat_counts = Counter(r.scam_category for r in results)
    category_distribution = [{"category": k, "count": v} for k, v in cat_counts.most_common(8)]

    verdict_counts = Counter(r.verdict for r in results)

    return {
        "stats": {
            "total_users": total_users,
            "total_scans": total_scans,
            "total_reports": total_reports,
            "pending_reports": pending_reports,
            "false_positive_flags": flagged_fp,
        },
        "category_distribution": category_distribution,
        "verdict_distribution": [{"verdict": k, "count": v} for k, v in verdict_counts.items()],
        "integrations_summary": {
            "gemini_ai": "configured" if settings.GEMINI_API_KEY else "unconfigured_demo_fallback",
            "google_safe_browsing": "configured" if settings.GOOGLE_SAFE_BROWSING_API_KEY else "unconfigured",
            "virustotal": "configured" if settings.VIRUSTOTAL_API_KEY else "unconfigured",
            "urlscan": "configured" if settings.URLSCAN_API_KEY else "unconfigured",
        },
    }


@router.get("/users")
async def admin_list_users(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "is_active": u.is_active,
            "last_login_at": u.last_login_at,
            "created_at": u.created_at,
        }
        for u in users
    ]


@router.patch("/users/{user_id}")
async def admin_update_user(
    user_id: str,
    payload: AdminUserUpdateRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found.")
    if target.id == current_user.id and payload.is_active is False:
        raise HTTPException(status_code=400, detail="Administrators cannot deactivate their own active account.")

    changes = {}
    if payload.role is not None:
        changes["role"] = f"{target.role} -> {payload.role}"
        target.role = payload.role
    if payload.is_active is not None:
        changes["is_active"] = f"{target.is_active} -> {payload.is_active}"
        target.is_active = payload.is_active

    db.add(
        AdminAuditLog(
            actor_user_id=current_user.id,
            actor_role=current_user.role,
            action="admin_update_user",
            target_type="user",
            target_id=target.id,
            details=changes,
        )
    )
    db.commit()
    return {"status": "updated", "user_id": target.id, "role": target.role, "is_active": target.is_active}


@router.get("/reports")
async def admin_list_reports(
    current_user: User = Depends(require_moderator_or_admin),
    db: Session = Depends(get_db),
):
    rows = db.query(ThreatReport).order_by(ThreatReport.created_at.desc()).limit(100).all()
    return [
        {
            "id": r.id,
            "threat_category": r.threat_category,
            "indicator_type": r.indicator_type,
            "masked_identifier": r.masked_identifier,
            "description": r.description,
            "observed_date": r.observed_date,
            "duplicate_count": r.duplicate_count,
            "verification_status": r.verification_status,
            "moderator_notes": r.moderator_notes,
            "reviewed_at": r.reviewed_at,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.patch("/reports/{report_id}")
async def admin_moderate_report(
    report_id: str,
    payload: AdminReportModerateRequest,
    current_user: User = Depends(require_moderator_or_admin),
    db: Session = Depends(get_db),
):
    report = db.query(ThreatReport).filter(ThreatReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Threat report not found.")

    prev_status = report.verification_status
    report.verification_status = payload.verification_status
    report.moderator_notes = sanitize_text_input(payload.moderator_notes, 1500)
    report.moderator_id = current_user.id
    report.reviewed_at = datetime.now(timezone.utc)

    if report.reporter_user_id:
        db.add(
            Notification(
                user_id=report.reporter_user_id,
                title=f"Threat Report Status Updated: {payload.verification_status.replace('_', ' ').title()}",
                message=f"Moderator reviewed report '{report.masked_identifier}': {report.moderator_notes}",
                notification_type="report",
                link_url="/intelligence",
            )
        )

    db.add(
        AdminAuditLog(
            actor_user_id=current_user.id,
            actor_role=current_user.role,
            action="moderate_threat_report",
            target_type="threat_report",
            target_id=report.id,
            details={"transition": f"{prev_status} -> {payload.verification_status}"},
        )
    )
    db.commit()
    return {"status": "moderated", "report_id": report.id, "verification_status": report.verification_status}


@router.get("/campaigns")
async def admin_list_campaigns(
    current_user: User = Depends(require_moderator_or_admin),
    db: Session = Depends(get_db),
):
    return db.query(ScamCampaign).order_by(ScamCampaign.created_at.desc()).all()


@router.post("/campaigns")
async def admin_create_campaign(
    payload: AdminCampaignCreateRequest,
    current_user: User = Depends(require_moderator_or_admin),
    db: Session = Depends(get_db),
):
    slug = re.sub(r"[^a-z0-9]+", "-", payload.title.lower()).strip("-")[:90] + f"-{int(datetime.now(timezone.utc).timestamp()) % 10000}"
    camp = ScamCampaign(
        slug=slug,
        title=sanitize_text_input(payload.title, 200),
        scam_category=sanitize_text_input(payload.scam_category, 120),
        impersonated_brand=sanitize_text_input(payload.impersonated_brand or "", 120) or None,
        region_focus=sanitize_text_input(payload.region_focus, 64),
        description=sanitize_text_input(payload.description, 2000),
        message_pattern=sanitize_text_input(payload.message_pattern or "", 1000) or None,
        verification_status=payload.verification_status,
        severity=payload.severity,
        is_demo_data=(payload.verification_status == "demonstration"),
    )
    db.add(camp)
    db.flush()
    db.add(
        AdminAuditLog(
            actor_user_id=current_user.id,
            actor_role=current_user.role,
            action="create_scam_campaign",
            target_type="scam_campaign",
            target_id=camp.id,
            details={"title": camp.title},
        )
    )
    db.commit()
    return camp


@router.get("/rules")
async def admin_list_rules(
    current_user: User = Depends(require_moderator_or_admin),
    db: Session = Depends(get_db),
):
    return db.query(DetectionRule).order_by(DetectionRule.code.asc()).all()


@router.patch("/rules/{rule_id}")
async def admin_update_rule(
    rule_id: str,
    payload: AdminRuleUpdateRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rule = db.query(DetectionRule).filter(DetectionRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found.")
    if payload.weight is not None:
        rule.weight = payload.weight
    if payload.severity is not None:
        rule.severity = payload.severity
    if payload.is_enabled is not None:
        rule.is_enabled = payload.is_enabled
    if payload.pattern_summary is not None:
        rule.pattern_summary = sanitize_text_input(payload.pattern_summary, 1000)

    db.add(
        AdminAuditLog(
            actor_user_id=current_user.id,
            actor_role=current_user.role,
            action="update_detection_rule",
            target_type="detection_rule",
            target_id=rule.id,
            details={"code": rule.code, "is_enabled": rule.is_enabled, "weight": rule.weight},
        )
    )
    db.commit()
    return rule


@router.get("/feedback")
async def admin_list_false_positives(
    current_user: User = Depends(require_moderator_or_admin),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(SavedInvestigation, ScanRequest)
        .join(ScanRequest, SavedInvestigation.scan_request_id == ScanRequest.id)
        .filter(SavedInvestigation.is_false_positive_flagged.is_(True))
        .order_by(SavedInvestigation.updated_at.desc())
        .all()
    )
    return [
        {
            "investigation_id": saved.id,
            "scan_id": req.id,
            "detected_type": req.detected_type,
            "input_preview": req.input_preview,
            "verdict": req.result.verdict if req.result else "unknown",
            "risk_score": req.result.risk_score if req.result else 0,
            "false_positive_reason": saved.false_positive_reason,
            "flagged_at": saved.updated_at,
        }
        for saved, req in rows
    ]


@router.get("/integrations")
async def admin_integration_status(
    current_user: User = Depends(require_moderator_or_admin),
    db: Session = Depends(get_db),
):
    logs = db.query(ApiIntegrationLog).order_by(ApiIntegrationLog.created_at.desc()).limit(30).all()
    return {
        "providers": [
            {
                "name": "Google Gemini AI",
                "provider_key": "gemini_ai",
                "configured": bool(settings.GEMINI_API_KEY),
                "mode": "live_api" if settings.GEMINI_API_KEY else "deterministic_fallback",
                "model": settings.GEMINI_MODEL,
            },
            {
                "name": "Google Safe Browsing",
                "provider_key": "google_safebrowsing",
                "configured": bool(settings.GOOGLE_SAFE_BROWSING_API_KEY),
                "mode": "live_api_when_consented" if settings.GOOGLE_SAFE_BROWSING_API_KEY else "unavailable",
            },
            {
                "name": "VirusTotal v3",
                "provider_key": "virustotal",
                "configured": bool(settings.VIRUSTOTAL_API_KEY),
                "mode": "live_api_when_consented" if settings.VIRUSTOTAL_API_KEY else "unavailable",
            },
            {
                "name": "URLScan.io",
                "provider_key": "urlscan",
                "configured": bool(settings.URLSCAN_API_KEY),
                "mode": "live_api_when_consented" if settings.URLSCAN_API_KEY else "unavailable",
            },
        ],
        "recent_logs": [
            {
                "id": l.id,
                "provider_name": l.provider_name,
                "endpoint_action": l.endpoint_action,
                "status": l.status,
                "latency_ms": l.latency_ms,
                "http_status": l.http_status,
                "error_summary": l.error_summary,
                "created_at": l.created_at,
            }
            for l in logs
        ],
    }


@router.get("/audit-logs")
async def admin_audit_logs(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    logs = db.query(AdminAuditLog).order_by(AdminAuditLog.created_at.desc()).limit(100).all()
    return [
        {
            "id": l.id,
            "actor_user_id": l.actor_user_id,
            "actor_role": l.actor_role,
            "action": l.action,
            "target_type": l.target_type,
            "target_id": l.target_id,
            "details": l.details,
            "ip_address": l.ip_address,
            "created_at": l.created_at,
        }
        for l in logs
    ]
