import base64
import json
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.orm import ApiIntegrationLog

settings = get_settings()


async def generate_gemini_analysis(
    content_summary: str,
    detected_type: str,
    rule_indicators: List[Dict[str, Any]],
    language: str = "en",
    image_bytes: Optional[bytes] = None,
    image_mime: Optional[str] = None,
    db: Optional[Session] = None,
) -> Dict[str, Any]:
    """
    Calls Google Gemini API for structured explainable scam reasoning & multilingual explanation.
    Returns transparent status ('executed' vs 'unavailable') so scoring engine never fabricates AI output.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    if not settings.GEMINI_API_KEY:
        if db:
            try:
                db.add(ApiIntegrationLog(
                    provider_name="gemini_ai",
                    endpoint_action="generateContent",
                    status="unavailable",
                    error_summary="GEMINI_API_KEY not configured",
                ))
                db.flush()
            except Exception:
                pass
        return {
            "status": "unavailable",
            "source_record": {
                "source": f"Google Gemini ({settings.GEMINI_MODEL})",
                "status": "unavailable",
                "checked_at": now_iso,
                "detail": "GEMINI_API_KEY not configured; deterministic rule-based explainability active.",
                "is_live_intelligence": False,
            },
            "data": None,
        }

    lang_label = {
        "en": "clear, accessible English",
        "ta": "clear natural Tamil script (தமிழ்)",
        "tanglish": "natural conversational Tanglish (Tamil written in English letters)",
        "hi": "clear natural Hindi (हिन्दी)",
    }.get(language, "clear English")

    prompt = (
        "You are SCAMNEX, a cybersecurity analyst AI protecting everyday users (especially in India).\n"
        "Analyze the submitted content and deterministic rule findings. NEVER claim something is '100% safe'.\n"
        "NEVER fabricate URLs, domain ages, or threat matches that were not observed.\n"
        "Return ONLY valid JSON with keys:\n"
        "  summary_en (string: concise 2-3 sentence plain-language assessment in English),\n"
        f"  localized_explanation (string: explanation written in {lang_label}),\n"
        "  scam_category (string),\n"
        "  ai_risk_adjustment (integer between -10 and +20),\n"
        "  additional_indicators (array of objects with title, severity [low|medium|high|critical], why_it_matters),\n"
        "  attack_storyboard (array of up to 4 objects with step, stage, description),\n"
        "  recommended_actions (array of 3-5 clear imperative actions).\n\n"
        f"Detected Input Type: {detected_type}\n"
        f"Submitted Content (truncated for safety):\n{content_summary[:3000]}\n\n"
        f"Rule Indicators Already Observed:\n{json.dumps(rule_indicators[:12], ensure_ascii=False)}"
    )

    parts: List[Dict[str, Any]] = [{"text": prompt}]
    if image_bytes and image_mime:
        parts.append({
            "inline_data": {
                "mime_type": image_mime,
                "data": base64.b64encode(image_bytes).decode("ascii"),
            }
        })

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent"
    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": {
            "temperature": 0.2,
            "responseMimeType": "application/json",
        },
    }

    t0 = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.post(url, params={"key": settings.GEMINI_API_KEY}, json=payload)
        ms = int((time.perf_counter() - t0) * 1000)

        if resp.status_code == 200:
            raw_json = resp.json()
            text_out = raw_json["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(text_out)
            if db:
                try:
                    db.add(ApiIntegrationLog(
                        provider_name="gemini_ai",
                        endpoint_action="generateContent",
                        status="success",
                        latency_ms=ms,
                        http_status=200,
                    ))
                    db.flush()
                except Exception:
                    pass
            return {
                "status": "executed",
                "source_record": {
                    "source": f"Google Gemini ({settings.GEMINI_MODEL})",
                    "status": "executed",
                    "checked_at": now_iso,
                    "detail": f"Structured AI analysis completed in {ms} ms.",
                    "is_live_intelligence": True,
                },
                "data": parsed,
            }

        if db:
            try:
                db.add(ApiIntegrationLog(
                    provider_name="gemini_ai",
                    endpoint_action="generateContent",
                    status="error",
                    latency_ms=ms,
                    http_status=resp.status_code,
                    error_summary=resp.text[:200],
                ))
                db.flush()
            except Exception:
                pass
        return {
            "status": "unavailable",
            "source_record": {
                "source": f"Google Gemini ({settings.GEMINI_MODEL})",
                "status": "unavailable",
                "checked_at": now_iso,
                "detail": f"Gemini returned HTTP {resp.status_code}; deterministic explanation used.",
                "is_live_intelligence": False,
            },
            "data": None,
        }
    except Exception as exc:
        if db:
            try:
                db.add(ApiIntegrationLog(
                    provider_name="gemini_ai",
                    endpoint_action="generateContent",
                    status="error",
                    error_summary=type(exc).__name__,
                ))
                db.flush()
            except Exception:
                pass
        return {
            "status": "unavailable",
            "source_record": {
                "source": f"Google Gemini ({settings.GEMINI_MODEL})",
                "status": "unavailable",
                "checked_at": now_iso,
                "detail": f"Gemini call failed gracefully ({type(exc).__name__}); deterministic explanation used.",
                "is_live_intelligence": False,
            },
            "data": None,
        }
