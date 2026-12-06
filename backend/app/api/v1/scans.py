from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import enforce_rate_limit
from app.core.security import mask_sensitive_preview, sanitize_text_input, sha256_text
from app.models.orm import (
    Notification,
    SavedInvestigation,
    ScanEvidence,
    ScanRequest,
    ScanResult,
    User,
)
from app.schemas.scan import (
    EmailScanRequest,
    EvidenceItem,
    FalsePositiveFeedbackRequest,
    MessageScanRequest,
    QrPayloadScanRequest,
    SaveInvestigationRequest,
    ScanInvestigationResponse,
    UniversalScanRequest,
    UrlScanRequest,
)
from app.services.scoring_engine import run_full_investigation

router = APIRouter(tags=["Scam Scanner & Investigations"])
settings = get_settings()


def _persist_scan(
    db: Session,
    user: Optional[User],
    submitted_type: str,
    raw_content: str,
    language: str,
    allow_external_lookup: bool,
    store_evidence: bool,
    investigation: Dict[str, Any],
) -> ScanRequest:
    retention_days = (user.profile.retention_days if user and user.profile else settings.DEFAULT_SCAN_RETENTION_DAYS)
    should_store_raw = store_evidence and (user.profile.store_scan_content if user and user.profile else True)

    preview = mask_sensitive_preview(raw_content or f"[{submitted_type} upload]")
    req = ScanRequest(
        user_id=user.id if user else None,
        submitted_type=submitted_type,
        detected_type=investigation["detected_type"],
        input_preview=preview,
        input_hash=sha256_text(raw_content or preview),
        raw_content_encrypted=mask_sensitive_preview(raw_content, max_len=6000) if should_store_raw else None,
        language_requested=language,
        external_lookup_consented=allow_external_lookup,
        store_evidence_consented=should_store_raw,
        status="completed",
        expires_at=datetime.now(timezone.utc) + timedelta(days=retention_days),
    )
    db.add(req)
    db.flush()

    res = ScanResult(
        scan_request_id=req.id,
        verdict=investigation["verdict"],
        risk_score=investigation["risk_score"],
        confidence_level=investigation["confidence_level"],
        scam_category=investigation["scam_category"],
        summary_explanation=investigation["summary_explanation"],
        localized_explanation=investigation.get("localized_explanation"),
        attack_storyboard=investigation["attack_storyboard"],
        recommended_actions=investigation["recommended_actions"],
        safety_education=investigation["safety_education"],
        pipeline_steps=investigation["pipeline_steps"],
        source_transparency=investigation["source_transparency"],
        extracted_metadata=investigation["extracted_metadata"],
        analysis_mode=investigation["analysis_mode"],
    )
    db.add(res)
    db.flush()

    for ev in investigation["evidence"]:
        db.add(
            ScanEvidence(
                scan_result_id=res.id,
                indicator_code=ev["indicator_code"],
                title=ev["title"],
                severity=ev["severity"],
                category=ev["category"],
                observed_value=ev.get("observed_value"),
                why_it_matters=ev["why_it_matters"],
                source_engine=ev["source_engine"],
                is_verified_signal=ev.get("is_verified_signal", True),
            )
        )

    if user and investigation["verdict"] == "High Risk":
        db.add(
            Notification(
                user_id=user.id,
                title=f"High Risk Detection: {investigation['scam_category']}",
                message=f"Scan {req.id[:8]} scored {investigation['risk_score']}/100 ({investigation['verdict']}). Review recommended precautions.",
                notification_type="scan",
                link_url=f"/investigations/view?id={req.id}",
            )
        )

    db.commit()
    db.refresh(req)
    return req


def _to_response(req: ScanRequest, saved: Optional[SavedInvestigation] = None) -> ScanInvestigationResponse:
    res = req.result
    return ScanInvestigationResponse(
        scan_id=req.id,
        submitted_type=req.submitted_type,
        detected_type=req.detected_type,
        input_preview=req.input_preview or "",
        verdict=res.verdict,
        risk_score=res.risk_score,
        confidence_level=res.confidence_level,
        scam_category=res.scam_category,
        summary_explanation=res.summary_explanation,
        localized_explanation=res.localized_explanation,
        evidence=[
            EvidenceItem(
                indicator_code=e.indicator_code,
                title=e.title,
                severity=e.severity,
                category=e.category,
                observed_value=e.observed_value,
                why_it_matters=e.why_it_matters,
                source_engine=e.source_engine,
                is_verified_signal=e.is_verified_signal,
            )
            for e in res.evidences
        ],
        attack_storyboard=res.attack_storyboard,
        recommended_actions=res.recommended_actions,
        safety_education=res.safety_education,
        pipeline_steps=res.pipeline_steps,
        source_transparency=res.source_transparency,
        extracted_metadata=res.extracted_metadata,
        analysis_mode=res.analysis_mode,
        is_saved=saved is not None,
        is_false_positive_flagged=saved.is_false_positive_flagged if saved else False,
        created_at=req.created_at,
    )


@router.post("/scan/universal", response_model=ScanInvestigationResponse)
async def scan_universal(
    request: Request,
    payload: UniversalScanRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    await enforce_rate_limit(request, bucket="scan", limit=45)
    cleaned = sanitize_text_input(payload.content)
    if len(cleaned) < 2:
        raise HTTPException(status_code=400, detail="Please enter valid content to analyze.")
    inv = await run_full_investigation(
        submitted_type=payload.submitted_type,
        content=cleaned,
        language=payload.language,
        allow_external_lookup=payload.allow_external_lookup,
        platform=payload.source_platform or "universal",
        db=db,
    )
    req = _persist_scan(db, current_user, payload.submitted_type, cleaned, payload.language, payload.allow_external_lookup, payload.store_evidence, inv)
    return _to_response(req)


@router.post("/scan/url", response_model=ScanInvestigationResponse)
async def scan_url(
    request: Request,
    payload: UrlScanRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    await enforce_rate_limit(request, bucket="scan", limit=45)
    cleaned = sanitize_text_input(payload.url, max_length=4096)
    inv = await run_full_investigation(
        submitted_type="url",
        content=cleaned,
        language=payload.language,
        allow_external_lookup=payload.allow_external_lookup,
        db=db,
    )
    req = _persist_scan(db, current_user, "url", cleaned, payload.language, payload.allow_external_lookup, payload.store_evidence, inv)
    return _to_response(req)


@router.post("/scan/message", response_model=ScanInvestigationResponse)
async def scan_message(
    request: Request,
    payload: MessageScanRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    await enforce_rate_limit(request, bucket="scan", limit=45)
    cleaned = sanitize_text_input(payload.message)
    inv = await run_full_investigation(
        submitted_type="message",
        content=cleaned,
        language=payload.language,
        allow_external_lookup=payload.allow_external_lookup,
        platform=payload.platform,
        db=db,
    )
    req = _persist_scan(db, current_user, "message", cleaned, payload.language, payload.allow_external_lookup, payload.store_evidence, inv)
    return _to_response(req)


@router.post("/scan/email", response_model=ScanInvestigationResponse)
async def scan_email(
    request: Request,
    payload: EmailScanRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    await enforce_rate_limit(request, bucket="scan", limit=45)
    cleaned = sanitize_text_input(payload.raw_email_or_body, max_length=40000)
    inv = await run_full_investigation(
        submitted_type="email",
        content=cleaned,
        language=payload.language,
        allow_external_lookup=payload.allow_external_lookup,
        email_fields={
            "sender_address": payload.sender_address,
            "sender_display_name": payload.sender_display_name,
            "reply_to": payload.reply_to,
            "subject": payload.subject,
            "headers_text": payload.headers_text,
            "attachment_names": payload.attachment_names,
        },
        db=db,
    )
    preview_src = f"{payload.subject or ''} | {payload.sender_address or ''} | {cleaned[:140]}".strip(" |")
    req = _persist_scan(db, current_user, "email", preview_src, payload.language, payload.allow_external_lookup, payload.store_evidence, inv)
    return _to_response(req)


@router.post("/scan/image", response_model=ScanInvestigationResponse)
async def scan_image(
    request: Request,
    file: UploadFile = File(...),
    language: str = Form("en"),
    allow_external_lookup: bool = Form(False),
    store_evidence: bool = Form(True),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    await enforce_rate_limit(request, bucket="upload", limit=25)
    raw_bytes = await file.read(settings.max_upload_bytes + 1)
    if len(raw_bytes) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail=f"Image exceeds {settings.MAX_UPLOAD_SIZE_MB} MB limit.")
    try:
        inv = await run_full_investigation(
            submitted_type="image",
            language=language,
            allow_external_lookup=allow_external_lookup,
            image_bytes=raw_bytes,
            image_filename=file.filename or "screenshot.png",
            image_mime=file.content_type or "image/png",
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    ocr_preview = inv["extracted_metadata"].get("ocr_text") or f"Image upload: {file.filename or 'screenshot'}"
    req = _persist_scan(db, current_user, "image", ocr_preview, language, allow_external_lookup, store_evidence, inv)
    return _to_response(req)


@router.post("/scan/qr", response_model=ScanInvestigationResponse)
async def scan_qr_image(
    request: Request,
    file: UploadFile = File(...),
    language: str = Form("en"),
    allow_external_lookup: bool = Form(False),
    store_evidence: bool = Form(True),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    await enforce_rate_limit(request, bucket="upload", limit=25)
    raw_bytes = await file.read(settings.max_upload_bytes + 1)
    if len(raw_bytes) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail=f"QR image exceeds {settings.MAX_UPLOAD_SIZE_MB} MB limit.")
    try:
        inv = await run_full_investigation(
            submitted_type="qr",
            language=language,
            allow_external_lookup=allow_external_lookup,
            image_bytes=raw_bytes,
            image_filename=file.filename or "qr.png",
            image_mime=file.content_type or "image/png",
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    qr_list = inv["extracted_metadata"].get("qr_payloads") or []
    preview = " | ".join(qr_list) if qr_list else f"QR image ({file.filename or 'qr'}) — no QR pattern decoded"
    req = _persist_scan(db, current_user, "qr", preview, language, allow_external_lookup, store_evidence, inv)
    return _to_response(req)


@router.post("/scan/qr/payload", response_model=ScanInvestigationResponse)
async def scan_qr_payload(
    request: Request,
    payload: QrPayloadScanRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    await enforce_rate_limit(request, bucket="scan", limit=45)
    cleaned = sanitize_text_input(payload.payload, max_length=8000)
    inv = await run_full_investigation(
        submitted_type="qr",
        content=cleaned,
        language=payload.language,
        allow_external_lookup=payload.allow_external_lookup,
        db=db,
    )
    req = _persist_scan(db, current_user, "qr", cleaned, payload.language, payload.allow_external_lookup, payload.store_evidence, inv)
    return _to_response(req)


@router.get("/scans", response_model=List[ScanInvestigationResponse])
async def list_scans(
    verdict: Optional[str] = Query(default=None),
    scan_type: Optional[str] = Query(default=None),
    limit: int = Query(default=30, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(ScanRequest).join(ScanResult).filter(ScanRequest.user_id == current_user.id)
    if verdict:
        q = q.filter(ScanResult.verdict == verdict)
    if scan_type:
        q = q.filter(ScanRequest.detected_type == scan_type)
    scans = q.order_by(ScanRequest.created_at.desc()).limit(limit).all()

    saved_map = {
        s.scan_request_id: s
        for s in db.query(SavedInvestigation).filter(SavedInvestigation.user_id == current_user.id).all()
    }
    return [_to_response(s, saved_map.get(s.id)) for s in scans if s.result]


@router.get("/scans/{scan_id}", response_model=ScanInvestigationResponse)
async def get_scan_detail(
    scan_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    req = db.query(ScanRequest).filter(ScanRequest.id == scan_id).first()
    if not req or not req.result:
        raise HTTPException(status_code=404, detail="Scan investigation not found.")

    # Enforce privacy: anonymous scans are viewable only immediately or if owned by requester / admin
    if req.user_id is not None:
        if current_user is None or (req.user_id != current_user.id and current_user.role not in ("admin", "moderator")):
            raise HTTPException(status_code=403, detail="You do not have permission to view this investigation.")

    saved = None
    if current_user:
        saved = db.query(SavedInvestigation).filter(
            SavedInvestigation.user_id == current_user.id,
            SavedInvestigation.scan_request_id == req.id,
        ).first()
    return _to_response(req, saved)


@router.delete("/scans/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scan(
    scan_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    req = db.query(ScanRequest).filter(ScanRequest.id == scan_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Scan not found.")
    if req.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Cannot delete another user's scan.")
    db.delete(req)
    db.commit()
    return None


@router.post("/scans/{scan_id}/save")
async def save_investigation(
    scan_id: str,
    payload: SaveInvestigationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    req = db.query(ScanRequest).filter(ScanRequest.id == scan_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Scan not found.")
    if req.user_id and req.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Cannot save another user's private scan.")

    # Claim anonymous scan if user saves it immediately after signing in
    if req.user_id is None:
        req.user_id = current_user.id

    existing = db.query(SavedInvestigation).filter(
        SavedInvestigation.user_id == current_user.id,
        SavedInvestigation.scan_request_id == scan_id,
    ).first()
    if existing:
        existing.custom_title = payload.custom_title or existing.custom_title
        existing.analyst_notes = payload.analyst_notes if payload.analyst_notes is not None else existing.analyst_notes
        existing.tags = payload.tags or existing.tags
    else:
        existing = SavedInvestigation(
            user_id=current_user.id,
            scan_request_id=scan_id,
            custom_title=payload.custom_title or f"{req.detected_type.upper()} Investigation",
            analyst_notes=payload.analyst_notes,
            tags=payload.tags,
        )
        db.add(existing)
    db.commit()
    return {"status": "saved", "investigation_id": existing.id, "scan_id": scan_id}


@router.get("/investigations")
async def list_saved_investigations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(SavedInvestigation, ScanRequest)
        .join(ScanRequest, SavedInvestigation.scan_request_id == ScanRequest.id)
        .filter(SavedInvestigation.user_id == current_user.id)
        .order_by(SavedInvestigation.updated_at.desc())
        .all()
    )
    items = []
    for saved, req in rows:
        if not req.result:
            continue
        items.append({
            "saved_id": saved.id,
            "scan_id": req.id,
            "custom_title": saved.custom_title,
            "analyst_notes": saved.analyst_notes,
            "tags": saved.tags,
            "is_false_positive_flagged": saved.is_false_positive_flagged,
            "verdict": req.result.verdict,
            "risk_score": req.result.risk_score,
            "confidence_level": req.result.confidence_level,
            "scam_category": req.result.scam_category,
            "detected_type": req.detected_type,
            "input_preview": req.input_preview,
            "created_at": req.created_at,
        })
    return items


@router.post("/scans/{scan_id}/feedback")
async def flag_false_positive(
    scan_id: str,
    payload: FalsePositiveFeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    req = db.query(ScanRequest).filter(ScanRequest.id == scan_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Scan not found.")
    if req.user_id and req.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized.")

    saved = db.query(SavedInvestigation).filter(
        SavedInvestigation.user_id == current_user.id,
        SavedInvestigation.scan_request_id == scan_id,
    ).first()
    if not saved:
        saved = SavedInvestigation(
            user_id=current_user.id,
            scan_request_id=scan_id,
            custom_title=f"Feedback: {req.detected_type.upper()}",
        )
        db.add(saved)
    saved.is_false_positive_flagged = True
    saved.false_positive_reason = sanitize_text_input(payload.reason, 1500)
    db.commit()
    return {"status": "feedback_recorded", "scan_id": scan_id}
