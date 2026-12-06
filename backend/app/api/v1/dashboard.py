from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.orm import (
    EducationModule,
    Notification,
    SavedInvestigation,
    ScamCampaign,
    ScanRequest,
    User,
    UserLearningProgress,
)

router = APIRouter(tags=["Dashboard"])


@router.get("/dashboard")
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_scans = (
        db.query(ScanRequest)
        .filter(ScanRequest.user_id == current_user.id)
        .order_by(ScanRequest.created_at.desc())
        .all()
    )

    total_scans = len(user_scans)
    threats_detected = sum(
        1 for s in user_scans if s.result and s.result.verdict in ("High Risk", "Suspicious")
    )
    saved_count = (
        db.query(SavedInvestigation).filter(SavedInvestigation.user_id == current_user.id).count()
    )
    unread_notifications = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id, Notification.is_read.is_(False))
        .count()
    )

    # Risk distribution (derived purely from actual user scans)
    verdict_counts = Counter(s.result.verdict for s in user_scans if s.result)
    risk_distribution = [
        {"name": "High Risk", "count": verdict_counts.get("High Risk", 0), "color": "#FF5263"},
        {"name": "Suspicious", "count": verdict_counts.get("Suspicious", 0), "color": "#FFB84D"},
        {"name": "Needs Verification", "count": verdict_counts.get("Needs Verification", 0), "color": "#4F8CFF"},
        {"name": "No Known Threat Detected", "count": verdict_counts.get("No Known Threat Detected", 0), "color": "#20C997"},
    ]

    # 7-day scan activity timeline (real counts per day)
    today = datetime.now(timezone.utc).date()
    day_totals = defaultdict(lambda: {"scans": 0, "flagged": 0})
    for s in user_scans:
        d = s.created_at.date() if s.created_at else today
        if (today - d).days <= 6:
            day_totals[d]["scans"] += 1
            if s.result and s.result.verdict in ("High Risk", "Suspicious"):
                day_totals[d]["flagged"] += 1

    timeline = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        timeline.append({
            "date": day.strftime("%b %d"),
            "scans": day_totals[day]["scans"],
            "flagged": day_totals[day]["flagged"],
        })

    recent_investigations = [
        {
            "scan_id": s.id,
            "detected_type": s.detected_type,
            "input_preview": s.input_preview,
            "verdict": s.result.verdict,
            "risk_score": s.result.risk_score,
            "confidence_level": s.result.confidence_level,
            "scam_category": s.result.scam_category,
            "created_at": s.created_at,
        }
        for s in user_scans[:6]
        if s.result
    ]

    campaigns = db.query(ScamCampaign).order_by(ScamCampaign.created_at.desc()).limit(4).all()
    latest_intelligence = [
        {
            "id": c.id,
            "title": c.title,
            "scam_category": c.scam_category,
            "severity": c.severity,
            "verification_status": c.verification_status,
            "is_demo_data": c.is_demo_data,
        }
        for c in campaigns
    ]

    completed_ids = {
        p.module_id
        for p in db.query(UserLearningProgress)
        .filter(UserLearningProgress.user_id == current_user.id, UserLearningProgress.status == "completed")
        .all()
    }
    modules = db.query(EducationModule).order_by(EducationModule.order_index.asc()).all()
    recommended_lessons = [
        {
            "slug": m.slug,
            "title_en": m.title_en,
            "title_ta": m.title_ta,
            "category": m.category,
            "difficulty": m.difficulty,
            "estimated_minutes": m.estimated_minutes,
            "completed": m.id in completed_ids,
        }
        for m in modules[:3]
    ]

    top_cats = Counter(
        s.result.scam_category
        for s in user_scans
        if s.result and s.result.verdict in ("High Risk", "Suspicious")
    ).most_common(2)

    insights = [
        "Always check the registered Payee Name inside your UPI app before authorizing payments.",
        "SCAMNEX never sends private URLs to external threat-intel services unless you enable lookup consent.",
    ]
    if top_cats:
        insights.insert(0, f"Most frequent flagged pattern in your history: {top_cats[0][0]} ({top_cats[0][1]} scan(s)).")

    return {
        "user_name": current_user.full_name,
        "role": current_user.role,
        "awareness_score": current_user.profile.awareness_score if current_user.profile else 0,
        "stats": {
            "total_completed_scans": total_scans,
            "threats_detected": threats_detected,
            "saved_investigations": saved_count,
            "unread_notifications": unread_notifications,
        },
        "scan_activity_timeline": timeline,
        "risk_distribution": risk_distribution,
        "recent_investigations": recent_investigations,
        "latest_intelligence": latest_intelligence,
        "recommended_lessons": recommended_lessons,
        "protection_insights": insights,
    }
