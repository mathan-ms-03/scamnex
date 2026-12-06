import time
from datetime import datetime, timezone
from typing import Any, Dict, List

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.orm import ApiIntegrationLog

settings = get_settings()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _log_integration(
    db: Session | None,
    provider: str,
    action: str,
    status: str,
    latency_ms: int | None = None,
    http_status: int | None = None,
    error_summary: str | None = None,
) -> None:
    if db is None:
        return
    try:
        db.add(
            ApiIntegrationLog(
                provider_name=provider,
                endpoint_action=action,
                status=status,
                latency_ms=latency_ms,
                http_status=http_status,
                error_summary=(error_summary or "")[:250] or None,
            )
        )
        db.flush()
    except Exception:
        pass


async def run_external_threat_intel(
    urls: List[str],
    allow_external_lookup: bool,
    db: Session | None = None,
) -> Dict[str, Any]:
    """
    Runs configured external threat intelligence checks ONLY when explicitly consented.
    Never returns fabricated threat intelligence hits; clearly distinguishes live vs unavailable vs skipped.
    """
    sources: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []

    if not urls:
        return {"sources": sources, "findings": findings}

    primary_url = urls[0]

    # 1. Google Safe Browsing
    if not allow_external_lookup:
        sources.append({
            "source": "Google Safe Browsing",
            "status": "skipped_no_consent",
            "checked_at": _now_iso(),
            "detail": "Skipped external submission because external lookup consent was not enabled for this scan.",
            "is_live_intelligence": False,
        })
        _log_integration(db, "google_safebrowsing", "threatMatches:find", "skipped_no_consent")
    elif not settings.GOOGLE_SAFE_BROWSING_API_KEY:
        sources.append({
            "source": "Google Safe Browsing",
            "status": "unavailable",
            "checked_at": _now_iso(),
            "detail": "API key not configured on server; local heuristic checks completed.",
            "is_live_intelligence": False,
        })
        _log_integration(db, "google_safebrowsing", "threatMatches:find", "unavailable", error_summary="API key not configured")
    else:
        t0 = time.perf_counter()
        try:
            endpoint = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={settings.GOOGLE_SAFE_BROWSING_API_KEY}"
            payload = {
                "client": {"clientId": "scamnex-platform", "clientVersion": "1.0.0"},
                "threatInfo": {
                    "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"],
                    "platformTypes": ["ANY_PLATFORM"],
                    "threatEntryTypes": ["URL"],
                    "threatEntries": [{"url": u} for u in urls[:5]],
                },
            }
            async with httpx.AsyncClient(timeout=6.0) as client:
                r = await client.post(endpoint, json=payload)
            ms = int((time.perf_counter() - t0) * 1000)
            if r.status_code == 200:
                data = r.json()
                matches = data.get("matches", [])
                _log_integration(db, "google_safebrowsing", "threatMatches:find", "success", latency_ms=ms, http_status=200)
                if matches:
                    for m in matches:
                        findings.append({
                            "indicator_code": "EXT_GSB_MATCH",
                            "title": f"Google Safe Browsing Match ({m.get('threatType', 'THREAT')})",
                            "severity": "critical",
                            "category": "threat_intelligence",
                            "observed_value": m.get("threat", {}).get("url", primary_url),
                            "why_it_matters": "Google Safe Browsing lists this URL for social engineering, malware, or harmful software.",
                            "source_engine": "google_safebrowsing",
                        })
                    sources.append({
                        "source": "Google Safe Browsing",
                        "status": "executed",
                        "checked_at": _now_iso(),
                        "detail": f"Live check returned {len(matches)} threat match(es).",
                        "is_live_intelligence": True,
                    })
                else:
                    sources.append({
                        "source": "Google Safe Browsing",
                        "status": "executed",
                        "checked_at": _now_iso(),
                        "detail": "Live check returned 0 matches (not listed at query time).",
                        "is_live_intelligence": True,
                    })
            else:
                _log_integration(db, "google_safebrowsing", "threatMatches:find", "error", latency_ms=ms, http_status=r.status_code, error_summary=r.text[:160])
                sources.append({
                    "source": "Google Safe Browsing",
                    "status": "unavailable",
                    "checked_at": _now_iso(),
                    "detail": f"External service returned HTTP {r.status_code}; local analysis unaffected.",
                    "is_live_intelligence": False,
                })
        except Exception as exc:
            _log_integration(db, "google_safebrowsing", "threatMatches:find", "error", error_summary=type(exc).__name__)
            sources.append({
                "source": "Google Safe Browsing",
                "status": "unavailable",
                "checked_at": _now_iso(),
                "detail": f"Lookup failed gracefully ({type(exc).__name__}).",
                "is_live_intelligence": False,
            })

    # 2. VirusTotal API v3
    if not allow_external_lookup:
        sources.append({
            "source": "VirusTotal",
            "status": "skipped_no_consent",
            "checked_at": _now_iso(),
            "detail": "Skipped external submission because external lookup consent was not enabled.",
            "is_live_intelligence": False,
        })
        _log_integration(db, "virustotal", "urls:lookup", "skipped_no_consent")
    elif not settings.VIRUSTOTAL_API_KEY:
        sources.append({
            "source": "VirusTotal",
            "status": "unavailable",
            "checked_at": _now_iso(),
            "detail": "API key not configured on server.",
            "is_live_intelligence": False,
        })
        _log_integration(db, "virustotal", "urls:lookup", "unavailable", error_summary="API key not configured")
    else:
        import base64
        t0 = time.perf_counter()
        try:
            url_id = base64.urlsafe_b64encode(primary_url.encode()).decode().strip("=")
            headers = {"x-apikey": settings.VIRUSTOTAL_API_KEY}
            async with httpx.AsyncClient(timeout=6.0) as client:
                r = await client.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers=headers)
            ms = int((time.perf_counter() - t0) * 1000)
            if r.status_code == 200:
                stats = r.json().get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
                malicious = int(stats.get("malicious", 0))
                suspicious = int(stats.get("suspicious", 0))
                _log_integration(db, "virustotal", "urls:lookup", "success", latency_ms=ms, http_status=200)
                if malicious > 0 or suspicious > 0:
                    findings.append({
                        "indicator_code": "EXT_VT_DETECTIONS",
                        "title": f"VirusTotal Vendors Flagged URL ({malicious} malicious, {suspicious} suspicious)",
                        "severity": "critical" if malicious >= 2 else "high",
                        "category": "threat_intelligence",
                        "observed_value": primary_url,
                        "why_it_matters": "Independent security vendors in VirusTotal reported malicious or suspicious behavior for this URL.",
                        "source_engine": "virustotal",
                    })
                sources.append({
                    "source": "VirusTotal",
                    "status": "executed",
                    "checked_at": _now_iso(),
                    "detail": f"Live analysis stats: {malicious} malicious, {suspicious} suspicious.",
                    "is_live_intelligence": True,
                })
            elif r.status_code == 404:
                _log_integration(db, "virustotal", "urls:lookup", "success", latency_ms=ms, http_status=404, error_summary="Not previously indexed")
                sources.append({
                    "source": "VirusTotal",
                    "status": "executed",
                    "checked_at": _now_iso(),
                    "detail": "URL not previously indexed in VirusTotal cache (did not auto-upload private URL).",
                    "is_live_intelligence": True,
                })
            else:
                _log_integration(db, "virustotal", "urls:lookup", "error", latency_ms=ms, http_status=r.status_code)
                sources.append({
                    "source": "VirusTotal",
                    "status": "unavailable",
                    "checked_at": _now_iso(),
                    "detail": f"Returned HTTP {r.status_code}.",
                    "is_live_intelligence": False,
                })
        except Exception as exc:
            _log_integration(db, "virustotal", "urls:lookup", "error", error_summary=type(exc).__name__)
            sources.append({
                "source": "VirusTotal",
                "status": "unavailable",
                "checked_at": _now_iso(),
                "detail": f"Lookup failed gracefully ({type(exc).__name__}).",
                "is_live_intelligence": False,
            })

    # 3. URLScan.io (search only — respects privacy, avoids public submission without consent)
    if not allow_external_lookup:
        sources.append({
            "source": "URLScan.io",
            "status": "skipped_no_consent",
            "checked_at": _now_iso(),
            "detail": "Skipped external query because external lookup consent was not enabled.",
            "is_live_intelligence": False,
        })
        _log_integration(db, "urlscan", "search", "skipped_no_consent")
    elif not settings.URLSCAN_API_KEY:
        sources.append({
            "source": "URLScan.io",
            "status": "unavailable",
            "checked_at": _now_iso(),
            "detail": "API key not configured on server.",
            "is_live_intelligence": False,
        })
        _log_integration(db, "urlscan", "search", "unavailable", error_summary="API key not configured")
    else:
        from urllib.parse import urlparse
        domain = (urlparse(primary_url).hostname or "").strip()
        t0 = time.perf_counter()
        try:
            headers = {"API-Key": settings.URLSCAN_API_KEY}
            async with httpx.AsyncClient(timeout=6.0) as client:
                r = await client.get("https://urlscan.io/api/v1/search/", params={"q": f"domain:{domain}", "size": 3}, headers=headers)
            ms = int((time.perf_counter() - t0) * 1000)
            if r.status_code == 200:
                results = r.json().get("results", [])
                _log_integration(db, "urlscan", "search", "success", latency_ms=ms, http_status=200)
                sources.append({
                    "source": "URLScan.io",
                    "status": "executed",
                    "checked_at": _now_iso(),
                    "detail": f"Found {len(results)} historical public scan record(s) for domain {domain}.",
                    "is_live_intelligence": True,
                })
            else:
                _log_integration(db, "urlscan", "search", "error", latency_ms=ms, http_status=r.status_code)
                sources.append({
                    "source": "URLScan.io",
                    "status": "unavailable",
                    "checked_at": _now_iso(),
                    "detail": f"Returned HTTP {r.status_code}.",
                    "is_live_intelligence": False,
                })
        except Exception as exc:
            _log_integration(db, "urlscan", "search", "error", error_summary=type(exc).__name__)
            sources.append({
                "source": "URLScan.io",
                "status": "unavailable",
                "checked_at": _now_iso(),
                "detail": f"Query failed gracefully ({type(exc).__name__}).",
                "is_live_intelligence": False,
            })

    return {"sources": sources, "findings": findings}
