from collections import Counter
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.v1.education import recalculate_awareness_score
from app.core.database import get_db
from app.core.security import sanitize_text_input
from app.models.orm import (
    Notification,
    SavedInvestigation,
    ScanRequest,
    User,
    UserLearningProgress,
)
from app.schemas.auth import ProfileUpdateRequest
from app.schemas.education import ContactInquiryRequest, EmergencyAssistantRequest

router = APIRouter(tags=["Profile, Notifications & Emergency Guidance"])


@router.get("/profile")
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scans = db.query(ScanRequest).filter(ScanRequest.user_id == current_user.id).all()
    saved_count = db.query(SavedInvestigation).filter(SavedInvestigation.user_id == current_user.id).count()
    completed_modules = (
        db.query(UserLearningProgress)
        .filter(UserLearningProgress.user_id == current_user.id, UserLearningProgress.status == "completed")
        .count()
    )
    top_categories = [
        {"category": cat, "count": cnt}
        for cat, cnt in Counter(
            s.result.scam_category for s in scans if s.result and s.result.verdict != "No Known Threat Detected"
        ).most_common(5)
    ]
    prof = current_user.profile
    return {
        "user": {
            "id": current_user.id,
            "email": current_user.email,
            "full_name": current_user.full_name,
            "role": current_user.role,
            "created_at": current_user.created_at,
        },
        "preferences": {
            "preferred_language": prof.preferred_language if prof else "en",
            "theme_preference": prof.theme_preference if prof else "dark",
            "allow_external_lookup": prof.allow_external_lookup if prof else False,
            "store_scan_content": prof.store_scan_content if prof else True,
            "retention_days": prof.retention_days if prof else 30,
        },
        "safety_checklist": prof.safety_checklist if prof else {},
        "awareness_score": prof.awareness_score if prof else 0,
        "awareness_disclaimer": "The Digital Safety Awareness Score reflects completed SCAMNEX lessons and checklist items; it is an educational progress measure, not a security guarantee.",
        "stats": {
            "total_scans": len(scans),
            "saved_investigations": saved_count,
            "completed_modules": completed_modules,
            "frequent_scam_categories": top_categories,
        },
    }


@router.patch("/profile")
async def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prof = current_user.profile
    if payload.full_name is not None:
        current_user.full_name = sanitize_text_input(payload.full_name, 160)
    if prof:
        if payload.preferred_language is not None:
            prof.preferred_language = payload.preferred_language
        if payload.theme_preference is not None:
            prof.theme_preference = payload.theme_preference
        if payload.allow_external_lookup is not None:
            prof.allow_external_lookup = payload.allow_external_lookup
        if payload.store_scan_content is not None:
            prof.store_scan_content = payload.store_scan_content
        if payload.retention_days is not None:
            prof.retention_days = payload.retention_days
        if payload.safety_checklist is not None:
            merged = dict(prof.safety_checklist or {})
            for k, v in payload.safety_checklist.items():
                merged[str(k)] = bool(v)
            prof.safety_checklist = merged
        db.flush()
        recalculate_awareness_score(db, current_user)
    db.commit()
    return {"status": "updated", "awareness_score": prof.awareness_score if prof else 0}


@router.post("/profile/purge-expired")
async def purge_user_scans(
    delete_all_my_scans: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    q = db.query(ScanRequest).filter(ScanRequest.user_id == current_user.id)
    if not delete_all_my_scans:
        q = q.filter(ScanRequest.expires_at.isnot(None), ScanRequest.expires_at < now)
    deleted = 0
    for row in q.all():
        db.delete(row)
        deleted += 1
    db.commit()
    return {"purged_scans": deleted}


@router.get("/notifications")
async def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": n.id,
            "title": n.title,
            "message": n.message,
            "notification_type": n.notification_type,
            "link_url": n.link_url,
            "is_read": n.is_read,
            "created_at": n.created_at,
        }
        for n in rows
    ]


@router.patch("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = db.query(Notification).filter(Notification.id == notification_id, Notification.user_id == current_user.id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Notification not found.")
    row.is_read = True
    db.commit()
    return {"status": "read"}


@router.post("/emergency-guidance")
async def emergency_response_guidance(payload: EmergencyAssistantRequest):
    """
    Immediate Response Assistant for suspected scam encounters.
    Strictly never requests passwords, PINs, OTPs, or full financial credentials,
    and clearly states SCAMNEX cannot reverse payments or freeze accounts.
    """
    steps = []
    if payload.installed_remote_app:
        steps.append({
            "priority": "URGENT",
            "title": "Disconnect Device Network & Remove Remote Apps",
            "action": "Immediately turn off Wi-Fi/mobile data or enable Airplane Mode, uninstall AnyDesk/TeamViewer/QuickSupport/unknown APKs, and avoid opening banking apps until clean.",
        })
    if payload.shared_otp_or_pin or payload.money_lost:
        steps.append({
            "priority": "URGENT",
            "title": "Contact Your Bank / Payment Provider Immediately",
            "action": "Call the official fraud helpline printed on the back of your debit/credit card or inside your official banking/UPI app to request temporary card/UPI/netbanking block.",
        })
    if payload.country.lower() == "india" and (payload.money_lost or payload.shared_otp_or_pin):
        steps.append({
            "priority": "CRITICAL",
            "title": "Call National Cybercrime Helpline 1930 & Report Online",
            "action": "Dial 1930 promptly (speed improves freezing chances through banking channels) and submit details at https://cybercrime.gov.in/.",
        })
    if payload.clicked_suspicious_link:
        steps.append({
            "priority": "HIGH",
            "title": "Reset Compromised Account Passwords & Enable MFA",
            "action": "Using a clean trusted device, change passwords on affected email/banking/social accounts and enable app-based multi-factor authentication.",
        })

    steps.append({
        "priority": "RECOMMENDED",
        "title": "Preserve Evidence Without Altering Records",
        "action": "Take screenshots of SMS/WhatsApp chats, caller numbers, UPI transaction IDs (UTR), email headers, and website URLs for bank and police complaints.",
    })

    return {
        "disclaimer": (
            "IMPORTANT: SCAMNEX is an analysis and guidance platform. SCAMNEX cannot reverse payments, freeze bank accounts, recover lost funds, or access your bank credentials. "
            "Never share passwords, OTPs, UPI PINs, or full card numbers with anyone—including support portals."
        ),
        "incident_type": payload.incident_type,
        "immediate_steps": steps,
        "official_channels": [
            {"name": "India National Cybercrime Helpline", "contact": "1930", "url": "https://cybercrime.gov.in/"},
            {"name": "Sanchar Saathi (Chakshu Fraud Reporting)", "contact": "Online Portal", "url": "https://sancharsaathi.gov.in/"},
            {"name": "RBI Consumer Complaint Portal", "contact": "CMS Portal", "url": "https://cms.rbi.org.in/"},
        ],
    }


@router.post("/contact")
async def submit_contact_inquiry(payload: ContactInquiryRequest):
    return {
        "status": "received",
        "reference": f"SCN-{int(datetime.now(timezone.utc).timestamp())}",
        "note": "Thank you for contacting SCAMNEX. For active financial fraud in India, immediately dial 1930 or visit https://cybercrime.gov.in/ rather than waiting for email support.",
    }
