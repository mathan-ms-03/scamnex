from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.rate_limit import enforce_rate_limit
from app.core.security import mask_identifier_for_public, sanitize_text_input, sha256_text
from app.models.orm import Notification, ScamCampaign, ThreatIndicator, ThreatReport, ThreatSource, User
from app.schemas.intelligence import ThreatReportCreateRequest, ThreatReportResponse
from app.services.graph_service import build_relationship_graph
from app.services.india_intel_data import INDIA_SCAM_CATEGORIES, UPI_SAFETY_ASSISTANT

router = APIRouter(tags=["Threat Intelligence & Community Reporting"])


@router.get("/intelligence")
async def get_intelligence_overview(db: Session = Depends(get_db)):
    sources = db.query(ThreatSource).all()
    campaigns = db.query(ScamCampaign).order_by(ScamCampaign.created_at.desc()).all()
    indicators = db.query(ThreatIndicator).order_by(ThreatIndicator.created_at.desc()).limit(40).all()

    return {
        "transparency_notice": (
            "Items marked 'demonstration' are clearly labeled sample campaigns for education and system verification. "
            "Items marked 'user_reported' or 'under_review' are unverified submissions and are not proof of criminal activity."
        ),
        "sources": [
            {
                "code": s.code,
                "name": s.name,
                "source_type": s.source_type,
                "base_url": s.base_url,
                "description": s.description,
            }
            for s in sources
        ],
        "campaigns": [
            {
                "id": c.id,
                "slug": c.slug,
                "title": c.title,
                "scam_category": c.scam_category,
                "impersonated_brand": c.impersonated_brand,
                "region_focus": c.region_focus,
                "description": c.description,
                "message_pattern": c.message_pattern,
                "verification_status": c.verification_status,
                "severity": c.severity,
                "is_demo_data": c.is_demo_data,
            }
            for c in campaigns
        ],
        "indicators": [
            {
                "id": i.id,
                "indicator_type": i.indicator_type,
                "display_value": i.display_value,
                "scam_category": i.scam_category,
                "verification_status": i.verification_status,
                "confidence": i.confidence,
                "is_demo_data": i.is_demo_data,
            }
            for i in indicators
        ],
    }


@router.get("/intelligence/india")
async def get_india_scam_intelligence():
    return {
        "region": "India",
        "categories_count": len(INDIA_SCAM_CATEGORIES),
        "categories": INDIA_SCAM_CATEGORIES,
    }


@router.get("/intelligence/upi-assistant")
async def get_upi_assistant():
    return UPI_SAFETY_ASSISTANT


@router.get("/intelligence/graph")
async def get_relationship_graph(db: Session = Depends(get_db)):
    return build_relationship_graph(db)


@router.get("/threats")
async def get_public_threats(db: Session = Depends(get_db)):
    """Publicly exposes ONLY verified, authoritative, or clearly labeled demonstration indicators with PII masked."""
    indicators = (
        db.query(ThreatIndicator)
        .filter(
            ThreatIndicator.verification_status.in_(
                ["independently_verified", "confirmed_authoritative", "demonstration"]
            )
        )
        .order_by(ThreatIndicator.created_at.desc())
        .limit(50)
        .all()
    )
    reports = (
        db.query(ThreatReport)
        .filter(
            ThreatReport.verification_status.in_(
                ["independently_verified", "confirmed_authoritative", "under_review", "user_reported"]
            )
        )
        .order_by(ThreatReport.created_at.desc())
        .limit(30)
        .all()
    )
    return {
        "indicators": [
            {
                "id": i.id,
                "indicator_type": i.indicator_type,
                "display_value": i.display_value,
                "scam_category": i.scam_category,
                "verification_status": i.verification_status,
                "is_demo_data": i.is_demo_data,
            }
            for i in indicators
        ],
        "community_feed": [
            {
                "id": r.id,
                "threat_category": r.threat_category,
                "indicator_type": r.indicator_type,
                "masked_identifier": r.masked_identifier,
                "observed_date": r.observed_date,
                "duplicate_count": r.duplicate_count,
                "verification_status": r.verification_status,
                "created_at": r.created_at,
            }
            for r in reports
        ],
    }


@router.post("/reports", response_model=ThreatReportResponse, status_code=status.HTTP_201_CREATED)
async def submit_threat_report(
    request: Request,
    payload: ThreatReportCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    await enforce_rate_limit(request, bucket="report", limit=20)
    ident = sanitize_text_input(payload.submitted_identifier, 1000)
    ident_hash = sha256_text(ident.lower())
    masked = mask_identifier_for_public(ident, payload.indicator_type)

    # Duplicate report detection
    duplicate = (
        db.query(ThreatReport)
        .filter(ThreatReport.identifier_hash == ident_hash, ThreatReport.duplicate_of_report_id.is_(None))
        .first()
    )
    if duplicate:
        duplicate.duplicate_count += 1

    report = ThreatReport(
        reporter_user_id=current_user.id,
        threat_category=sanitize_text_input(payload.threat_category, 120),
        indicator_type=payload.indicator_type,
        submitted_identifier=ident,
        masked_identifier=masked,
        identifier_hash=ident_hash,
        description=sanitize_text_input(payload.description, 4000),
        supporting_evidence=sanitize_text_input(payload.supporting_evidence or "", 2000) or None,
        observed_date=payload.observed_date,
        duplicate_of_report_id=duplicate.id if duplicate else None,
        duplicate_count=1,
        verification_status="user_reported",
    )
    db.add(report)
    db.add(
        Notification(
            user_id=current_user.id,
            title="Community Threat Report Submitted",
            message=f"Report for '{masked}' received as 'user_reported'. Moderators review submissions before verification.",
            notification_type="report",
            link_url="/intelligence",
        )
    )
    db.commit()
    db.refresh(report)

    return ThreatReportResponse(
        id=report.id,
        threat_category=report.threat_category,
        indicator_type=report.indicator_type,
        masked_identifier=report.masked_identifier,
        description=report.description,
        observed_date=report.observed_date,
        duplicate_count=duplicate.duplicate_count if duplicate else report.duplicate_count,
        verification_status=report.verification_status,
        moderator_notes=report.moderator_notes,
        created_at=report.created_at,
    )


@router.get("/reports", response_model=List[ThreatReportResponse])
async def list_my_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(ThreatReport)
        .filter(ThreatReport.reporter_user_id == current_user.id)
        .order_by(ThreatReport.created_at.desc())
        .all()
    )
    return [
        ThreatReportResponse(
            id=r.id,
            threat_category=r.threat_category,
            indicator_type=r.indicator_type,
            masked_identifier=r.masked_identifier,
            description=r.description,
            observed_date=r.observed_date,
            duplicate_count=r.duplicate_count,
            verification_status=r.verification_status,
            moderator_notes=r.moderator_notes,
            created_at=r.created_at,
        )
        for r in rows
    ]
