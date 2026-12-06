import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.services.email_analyzer import analyze_email
from app.services.gemini_service import generate_gemini_analysis
from app.services.image_qr_analyzer import parse_upi_uri, validate_and_analyze_image
from app.services.india_intel_data import INDIA_SCAM_CATEGORIES, MULTILINGUAL_SUMMARIES
from app.services.message_analyzer import analyze_message
from app.services.threat_intel import run_external_threat_intel
from app.services.url_analyzer import analyze_url

SEVERITY_WEIGHTS = {
    "critical": 34,
    "high": 22,
    "medium": 13,
    "low": 6,
    "info": 0,
}


def detect_input_type(content: str, submitted_type: str = "universal") -> str:
    if submitted_type != "universal":
        return submitted_type
    stripped = content.strip()
    if stripped.lower().startswith("upi://"):
        return "qr"
    if re.fullmatch(r"https?://\S+", stripped, re.I) or (
        " " not in stripped and "." in stripped and len(stripped) < 260 and not "@" in stripped
    ):
        return "url"
    if re.search(r"^(from|subject|reply-to|return-path|received):", stripped, re.I | re.M):
        return "email"
    lower = stripped.lower()
    if any(k in lower for k in ("offer letter", "work from home", "part-time job", "registration fee", "hr department")):
        return "job_offer"
    if any(k in lower for k in ("upi", "collect request", "scan qr", "paytm", "phonepe", "gpay")):
        return "payment_request"
    return "message"


def _compute_risk_and_confidence(
    indicators: List[Dict[str, Any]],
    detected_type: str,
    remote_probe_ran: bool,
    external_intel_ran: bool,
    headers_supplied: bool,
    ai_adjustment: int = 0,
) -> tuple[int, str, str]:
    """
    Computes Risk Score (0-100), Verdict, and an independent Confidence Level.
    Confidence reflects evidence completeness/quality — NEVER conflated with risk score.
    """
    raw_score = 0
    seen_codes = set()
    for ind in indicators:
        code = ind.get("indicator_code", "")
        if code in seen_codes:
            continue
        seen_codes.add(code)
        raw_score += SEVERITY_WEIGHTS.get(ind.get("severity", "low"), 6)

    # Cap AI adjustment strictly so LLM cannot single-handedly override rule detections
    bounded_adj = max(-10, min(15, ai_adjustment))
    risk_score = max(0, min(100, raw_score + (bounded_adj if raw_score > 0 or bounded_adj > 0 else 0)))

    if risk_score >= 65:
        verdict = "High Risk"
    elif risk_score >= 35:
        verdict = "Suspicious"
    elif risk_score >= 15:
        verdict = "Needs Verification"
    else:
        verdict = "No Known Threat Detected"

    # Independent Confidence Assessment based on telemetry completeness
    evidence_signals = sum(1 for i in indicators if i.get("severity") in {"critical", "high", "medium"})
    if detected_type == "email" and not headers_supplied:
        confidence = "Medium" if evidence_signals >= 2 else "Low"
    elif detected_type in ("image", "qr") and evidence_signals == 0:
        confidence = "Medium"
    elif (remote_probe_ran or external_intel_ran) or evidence_signals >= 2:
        confidence = "High"
    elif detected_type in ("message", "social_message", "job_offer", "payment_request"):
        confidence = "Medium"
    else:
        confidence = "Medium"

    return risk_score, verdict, confidence


def _build_storyboard(detected_type: str, indicators: List[Dict[str, Any]], scam_category: str) -> List[Dict[str, Any]]:
    if not indicators:
        return []
    stages: List[Dict[str, Any]] = []
    codes = {i["indicator_code"] for i in indicators}

    stages.append({
        "step": 1,
        "stage": "Initial Lure / Contact",
        "description": f"Submission resembles a {scam_category.lower()} vector delivered via {detected_type.replace('_', ' ')}.",
        "evidence_link": indicators[0]["indicator_code"],
    })

    if any(c in codes for c in ("MSG_BANK_KYC_SUSPENSION", "MSG_EXTORTION_DIGITAL_ARREST", "MSG_URGENCY_PRESSURE", "MSG_LOTTERY_PRIZE_LURE", "MSG_JOB_WFH_TASK_SCAM")):
        stages.append({
            "step": len(stages) + 1,
            "stage": "Psychological Pressure / Bait",
            "description": "Applies urgency, fear of account freeze/arrest, or attractive financial promises to bypass critical verification.",
            "evidence_link": next((i["indicator_code"] for i in indicators if i["category"] in {"impersonation_urgency", "intimidation", "social_engineering", "job_scam", "prize_scam"}), None),
        })

    if any(c in codes for c in ("URL_SHORTENER", "URL_BRAND_IMPERSONATION", "URL_TYPOSQUATTING", "URL_PUNYCODE_HOMOGRAPH", "EMAIL_REPLY_TO_MISMATCH", "EMAIL_BRAND_ON_FREE_WEBMAIL")):
        stages.append({
            "step": len(stages) + 1,
            "stage": "Deceptive Redirection / Spoofing",
            "description": "Masks attacker identity using lookalike domains, shortened links, or mismatched email headers.",
            "evidence_link": next((i["indicator_code"] for i in indicators if "URL_" in i["indicator_code"] or "EMAIL_" in i["indicator_code"]), None),
        })

    if any(c in codes for c in ("MSG_OTP_PIN_HARVEST", "MSG_UPI_RECEIVE_PIN_TRAP", "QR_UPI_PAYMENT_INITIATOR", "MSG_REMOTE_ACCESS_APP", "URL_DIRECT_APK_DOWNLOAD", "URL_SENSITIVE_FORM_DETECTED")):
        stages.append({
            "step": len(stages) + 1,
            "stage": "Credential / Financial Extraction",
            "description": "Attempts to capture OTPs, UPI PINs, card credentials, screen access, or induce an outgoing payment.",
            "evidence_link": next((i["indicator_code"] for i in indicators if i["severity"] in {"critical", "high"}), None),
        })

    return stages[:4]


def _recommended_actions(verdict: str, detected_type: str, scam_category: str, upi_detected: bool) -> List[str]:
    actions: List[str] = []
    if verdict in ("High Risk", "Suspicious"):
        actions.append("Do not click links, download attachments, or reply with personal information.")
        actions.append("Verify the claim independently by typing the official website address directly or calling the verified number on the back of your bank card.")
    else:
        actions.append("Remain cautious: absence of known threat matches is not a guarantee of safety.")

    if upi_detected or "UPI" in scam_category or "QR" in scam_category:
        actions.append("Never enter a UPI PIN or scan a QR code to receive money or refunds—PIN entry only authorizes outgoing debits.")
    if detected_type == "email":
        actions.append("Inspect full email headers (SPF/DKIM/DMARC) and the exact domain after '@' before trusting the display name.")
    if verdict == "High Risk":
        actions.append("If you already shared an OTP, PIN, or transferred funds, contact your bank immediately, call 1930 (India), and report at https://cybercrime.gov.in/.")
    else:
        actions.append("Use SCAMNEX Community Threat Reporting if you have observed deceptive activity from this indicator.")
    return actions


def _match_education(scam_category: str) -> Dict[str, Any]:
    lower = scam_category.lower()
    for cat in INDIA_SCAM_CATEGORIES:
        if cat["title"].lower() in lower or lower in cat["title"].lower() or any(w in lower for w in cat["slug"].split("-") if len(w) > 3):
            return {
                "category_slug": cat["slug"],
                "title": cat["title"],
                "key_tip": cat["prevention_tips"][0],
                "official_resources": cat["official_resources"],
            }
    return {
        "category_slug": "phishing-and-account-takeover",
        "title": "Digital Verification Hygiene",
        "key_tip": "Verify domains, sender addresses, and payment requests through official channels before acting.",
        "official_resources": [
            {"name": "RBI Consumer Awareness", "url": "https://www.rbi.org.in/"},
            {"name": "National Cyber Crime Portal (1930)", "url": "https://cybercrime.gov.in/"},
        ],
    }


async def run_full_investigation(
    *,
    submitted_type: str,
    content: str = "",
    language: str = "en",
    allow_external_lookup: bool = False,
    platform: str = "unknown",
    email_fields: Optional[Dict[str, Any]] = None,
    image_bytes: Optional[bytes] = None,
    image_filename: Optional[str] = None,
    image_mime: Optional[str] = None,
    db: Optional[Session] = None,
) -> Dict[str, Any]:
    now_iso = datetime.now(timezone.utc).isoformat()
    detected_type = submitted_type if submitted_type in {"image", "qr"} and image_bytes else detect_input_type(content, submitted_type)

    indicators: List[Dict[str, Any]] = []
    source_transparency: List[Dict[str, Any]] = []
    extracted_urls: List[str] = []
    extracted_metadata: Dict[str, Any] = {}
    headers_supplied = False
    upi_detected = False
    scam_category = "General Digital Verification"
    remote_probe_ran = False
    pipeline_steps: List[Dict[str, Any]] = []

    pipeline_steps.append({"step_number": 1, "name": "Input Validation", "status": "completed", "summary": "Sanitized input and enforced size/SSRF security rules."})
    pipeline_steps.append({"step_number": 2, "name": "Input Type Detection", "status": "completed", "summary": f"Classified submission as '{detected_type}'."})

    # Step 3-5: Modality-specific inspection
    if image_bytes:
        img_out = validate_and_analyze_image(
            image_bytes,
            filename=image_filename or "upload.png",
            mode="qr_only" if detected_type == "qr" else "image",
        )
        if not img_out.valid:
            raise ValueError(img_out.error_message or "Invalid image file.")
        indicators.extend(img_out.indicators)
        extracted_urls.extend(img_out.extracted_urls)
        upi_detected = len(img_out.upi_details) > 0
        scam_category = img_out.likely_scam_category
        content = img_out.ocr_text or "\n".join(img_out.qr_payloads) or "[Uploaded Image Without Readable Text]"
        extracted_metadata.update({
            "image_format": img_out.image_format,
            "dimensions": f"{img_out.width}x{img_out.height}",
            "exif": img_out.exif_summary,
            "ocr_text": img_out.ocr_text,
            "ocr_engine_status": img_out.ocr_engine_status,
            "qr_payloads": img_out.qr_payloads,
            "upi_details": img_out.upi_details,
            "limitations": img_out.limitations,
        })
        source_transparency.append({
            "source": "SCAMNEX Image Forensics, QR & Local OCR",
            "status": "executed",
            "checked_at": now_iso,
            "detail": f"Validated {img_out.image_format} ({img_out.width}x{img_out.height}); QR decoded: {len(img_out.qr_payloads)}; OCR: {img_out.ocr_engine_status}.",
            "is_live_intelligence": False,
        })
    elif detected_type == "qr" and content.lower().startswith("upi://"):
        upi = parse_upi_uri(content.strip())
        if upi:
            upi_detected = True
            scam_category = "QR payment deception"
            extracted_metadata["upi_details"] = [upi]
            extracted_metadata["qr_payloads"] = [content.strip()]
            indicators.append({
                "indicator_code": "QR_UPI_PAYMENT_INITIATOR",
                "title": "UPI QR Payload Initiates an Outgoing Payment",
                "severity": "high",
                "category": "qr_upi_safety",
                "observed_value": f"Payee: {upi.get('payee_vpa') or 'Unknown'} | Amount: {upi.get('amount') or 'Open'}",
                "why_it_matters": "Scanning a UPI QR initiates a debit from your account. Never scan a QR or enter a PIN to receive money.",
                "source_engine": "scamnex_qr_inspector",
            })
        source_transparency.append({
            "source": "SCAMNEX QR & UPI URI Inspector",
            "status": "executed",
            "checked_at": now_iso,
            "detail": "Parsed UPI payment URI parameters locally.",
            "is_live_intelligence": False,
        })
    elif detected_type == "url":
        url_out = await analyze_url(content.strip(), allow_remote_probe=True)
        indicators.extend(url_out.indicators)
        extracted_urls.append(url_out.normalized_url)
        extracted_metadata.update(url_out.metadata)
        remote_probe_ran = url_out.remote_probe_status == "executed"
        if any(i["indicator_code"] in {"URL_BRAND_IMPERSONATION", "URL_TYPOSQUATTING"} for i in url_out.indicators):
            scam_category = "Phishing and account takeover attempts"
        elif any(i["indicator_code"] == "URL_DIRECT_APK_DOWNLOAD" for i in url_out.indicators):
            scam_category = "Fake government schemes"
        source_transparency.append({
            "source": "SCAMNEX Isolated URL & SSRF Inspector",
            "status": url_out.remote_probe_status if url_out.remote_probe_status == "blocked_ssrf" else "executed",
            "checked_at": now_iso,
            "detail": f"Static URL rules ran; isolated probe status: {url_out.remote_probe_status}.",
            "is_live_intelligence": remote_probe_ran,
        })
    elif detected_type == "email":
        ef = email_fields or {}
        em_out = analyze_email(
            raw_email_or_body=content,
            sender_address=ef.get("sender_address"),
            sender_display_name=ef.get("sender_display_name"),
            reply_to=ef.get("reply_to"),
            subject=ef.get("subject"),
            headers_text=ef.get("headers_text"),
            attachment_names=ef.get("attachment_names"),
        )
        headers_supplied = em_out.headers_supplied
        indicators.extend(em_out.indicators)
        extracted_urls.extend(em_out.extracted_urls)
        scam_category = em_out.likely_scam_category
        extracted_metadata.update({
            "sender_display_name": em_out.sender_display_name,
            "sender_address": em_out.sender_address,
            "sender_domain": em_out.sender_domain,
            "reply_to_address": em_out.reply_to_address,
            "subject": em_out.subject,
            "headers_supplied": em_out.headers_supplied,
            "auth_results": em_out.auth_results,
        })
        source_transparency.append({
            "source": "SCAMNEX Email Header & Spoofing Engine",
            "status": "executed",
            "checked_at": now_iso,
            "detail": "Analyzed supplied headers (SPF/DKIM/DMARC parsed)." if headers_supplied else "Analyzed email text/fields; SPF/DKIM/DMARC marked unavailable because raw headers were not supplied.",
            "is_live_intelligence": False,
        })
    else:
        msg_out = analyze_message(content, platform=platform)
        indicators.extend(msg_out.indicators)
        extracted_urls.extend(msg_out.extracted_urls)
        scam_category = msg_out.likely_scam_category
        upi_detected = len(msg_out.extracted_upi_ids) > 0 or ("upi" in content.lower())
        extracted_metadata.update({
            "platform": platform,
            "detected_languages": msg_out.detected_languages,
            "extracted_urls": msg_out.extracted_urls,
            "extracted_upi_ids": msg_out.extracted_upi_ids,
            "phone_numbers_found_count": msg_out.phone_count,
            "original_message_preserved": content[:4000],
        })
        source_transparency.append({
            "source": "SCAMNEX Multilingual NLP & Social Engineering Engine",
            "status": "executed",
            "checked_at": now_iso,
            "detail": f"Evaluated English/Tamil/Tanglish/Hindi indicators across {len(msg_out.detected_languages)} detected script(s).",
            "is_live_intelligence": False,
        })

    # Inspect extracted embedded URLs (for message / email / image / QR)
    if detected_type != "url" and extracted_urls:
        url_details = []
        for u in extracted_urls[:3]:
            u_out = await analyze_url(u, allow_remote_probe=False)
            indicators.extend(u_out.indicators)
            url_details.append(u_out.metadata)
        extracted_metadata["inspected_embedded_urls"] = url_details

    pipeline_steps.append({"step_number": 3, "name": "Content & Metadata Extraction", "status": "completed", "summary": f"Extracted {len(extracted_urls)} URL(s) and key structural attributes."})
    pipeline_steps.append({"step_number": 4, "name": "Indicator Detection", "status": "completed", "summary": f"Detected {len(indicators)} indicator(s) via independent rule engines."})
    pipeline_steps.append({"step_number": 5, "name": "Modality Security Checks", "status": "completed", "summary": "Completed domain, email auth, OCR, or QR safety checks."})

    # Step 6: External Threat Intelligence (consent-gated)
    ext_res = await run_external_threat_intel(extracted_urls, allow_external_lookup=allow_external_lookup, db=db)
    source_transparency.extend(ext_res["sources"])
    indicators.extend(ext_res["findings"])
    external_intel_ran = any(s["status"] == "executed" for s in ext_res["sources"])
    pipeline_steps.append({
        "step_number": 6,
        "name": "Threat Intelligence Lookup",
        "status": "completed",
        "summary": "Live threat intelligence queried." if external_intel_ran else "Respecting consent/config: external intel skipped or unavailable; local checks preserved.",
    })

    # Step 7: Gemini AI analysis (with transparent deterministic fallback)
    gemini_res = await generate_gemini_analysis(
        content_summary=content,
        detected_type=detected_type,
        rule_indicators=indicators,
        language=language,
        image_bytes=image_bytes,
        image_mime=image_mime,
        db=db,
    )
    source_transparency.append(gemini_res["source_record"])
    ai_data = gemini_res.get("data") or {}
    ai_adj = int(ai_data.get("ai_risk_adjustment", 0)) if isinstance(ai_data.get("ai_risk_adjustment"), (int, float)) else 0

    for extra in ai_data.get("additional_indicators", []) if isinstance(ai_data.get("additional_indicators"), list) else []:
        if isinstance(extra, dict) and extra.get("title"):
            indicators.append({
                "indicator_code": "AI_CONTEXT_SIGNAL",
                "title": str(extra["title"])[:180],
                "severity": extra.get("severity", "medium") if extra.get("severity") in SEVERITY_WEIGHTS else "medium",
                "category": "ai_contextual_reasoning",
                "observed_value": None,
                "why_it_matters": str(extra.get("why_it_matters", "AI identified suspicious contextual framing."))[:400],
                "source_engine": "gemini_ai",
            })

    pipeline_steps.append({
        "step_number": 7,
        "name": "AI Contextual Reasoning",
        "status": "completed" if gemini_res["status"] == "executed" else "fallback",
        "summary": "Gemini AI structured analysis complete." if gemini_res["status"] == "executed" else "Used deterministic explainable rule reasoning (Gemini API unavailable).",
    })

    # Step 8: Risk Score & Confidence
    risk_score, verdict, confidence_level = _compute_risk_and_confidence(
        indicators=indicators,
        detected_type=detected_type,
        remote_probe_ran=remote_probe_ran,
        external_intel_ran=external_intel_ran,
        headers_supplied=headers_supplied,
        ai_adjustment=ai_adj,
    )
    pipeline_steps.append({"step_number": 8, "name": "Risk Scoring", "status": "completed", "summary": f"Score {risk_score}/100 ({verdict}), Confidence: {confidence_level}."})

    # Step 9: Explanation & Storyboard
    final_category = str(ai_data.get("scam_category") or scam_category)
    if verdict == "No Known Threat Detected" and final_category == "General Digital Verification":
        final_category = "No Known Scam Pattern"

    base_en = MULTILINGUAL_SUMMARIES["en"][verdict]
    if indicators:
        top_titles = "; ".join(i["title"] for i in indicators[:3])
        deterministic_summary_en = f"{base_en} Key signals observed: {top_titles}."
    else:
        deterministic_summary_en = base_en

    summary_explanation = str(ai_data.get("summary_en") or deterministic_summary_en)
    localized_default = MULTILINGUAL_SUMMARIES.get(language, MULTILINGUAL_SUMMARIES["en"])[verdict]
    localized_explanation = str(ai_data.get("localized_explanation") or localized_default)

    storyboard = ai_data.get("attack_storyboard") if isinstance(ai_data.get("attack_storyboard"), list) and ai_data.get("attack_storyboard") else _build_storyboard(detected_type, indicators, final_category)
    pipeline_steps.append({"step_number": 9, "name": "Explainable Storyboard", "status": "completed", "summary": "Generated transparent reasoning and indicator breakdown."})

    # Step 10: Recommendations & Safety Education
    recommended_actions = (
        ai_data.get("recommended_actions")
        if isinstance(ai_data.get("recommended_actions"), list) and ai_data.get("recommended_actions")
        else _recommended_actions(verdict, detected_type, final_category, upi_detected)
    )
    safety_education = _match_education(final_category)
    pipeline_steps.append({"step_number": 10, "name": "Actionable Guidance", "status": "completed", "summary": "Attached safety steps and RBI/Cybercrime prevention guidance."})

    # Deduplicate indicators by indicator_code + observed_value
    deduped_indicators: List[Dict[str, Any]] = []
    seen = set()
    for ind in indicators:
        k = (ind["indicator_code"], ind.get("observed_value"))
        if k not in seen:
            seen.add(k)
            deduped_indicators.append(ind)

    return {
        "submitted_type": submitted_type,
        "detected_type": detected_type,
        "verdict": verdict,
        "risk_score": risk_score,
        "confidence_level": confidence_level,
        "scam_category": final_category,
        "summary_explanation": summary_explanation,
        "localized_explanation": localized_explanation,
        "evidence": deduped_indicators,
        "attack_storyboard": storyboard,
        "recommended_actions": recommended_actions,
        "safety_education": safety_education,
        "pipeline_steps": pipeline_steps,
        "source_transparency": source_transparency,
        "extracted_metadata": extracted_metadata,
        "analysis_mode": "hybrid_rule_gemini" if gemini_res["status"] == "executed" else "deterministic_rule_engine",
    }
