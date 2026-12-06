import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

import httpx
from bs4 import BeautifulSoup

from app.core.config import get_settings
from app.core.security import validate_public_url_ssrf_safe

settings = get_settings()

URL_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly",
    "cutt.ly", "rb.gy", "shorturl.at", "tiny.cc", "rebrand.ly", "v.gd", "bl.ink",
    "lnkd.in", "clck.ru", "s.id", "t.ly",
}

SUSPICIOUS_TLDS = {
    "xyz", "top", "click", "loan", "buzz", "tk", "ml", "ga", "cf", "gq",
    "work", "icu", "vip", "club", "cam", "cyou", "cfd", "sbs", "rest", "mom",
}

PROTECTED_BRANDS = {
    "sbi": ["sbi.co.in", "onlinesbi.sbi", "onlinesbi.com"],
    "hdfc": ["hdfcbank.com"],
    "icici": ["icicibank.com"],
    "axis": ["axisbank.com"],
    "kotak": ["kotak.com"],
    "paytm": ["paytm.com"],
    "phonepe": ["phonepe.com"],
    "googlepay": ["pay.google.com"],
    "gpay": ["pay.google.com"],
    "indiapost": ["indiapost.gov.in"],
    "epfo": ["epfindia.gov.in"],
    "incometax": ["incometax.gov.in"],
    "irctc": ["irctc.co.in"],
    "amazon": ["amazon.in", "amazon.com"],
    "flipkart": ["flipkart.com"],
    "whatsapp": ["whatsapp.com"],
    "microsoft": ["microsoft.com", "live.com", "office.com"],
    "google": ["google.com", "accounts.google.com"],
    "paypal": ["paypal.com"],
    "npci": ["npci.org.in"],
    "rbi": ["rbi.org.in"],
}

SUSPICIOUS_PATH_KEYWORDS = [
    "kyc", "verify", "verification", "pan-update", "account-block", "suspend",
    "unlock", "refund", "cashback", "prize", "lottery", "reward", "claim",
    "login-update", "ekyc", "aadhaar", "challan", "apk", "billing-fix",
]


def _levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a):
        curr = [i + 1]
        for j, cb in enumerate(b):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[j] + 1, prev[j + 1] + 1, prev[j] + cost))
        prev = curr
    return prev[-1]


def _extract_registered_root(hostname: str) -> str:
    parts = [p for p in hostname.split(".") if p]
    if len(parts) <= 2:
        return hostname
    # Handle common two-part public suffixes (.co.in, .gov.in, .org.in, .co.uk)
    if parts[-2] in {"co", "gov", "org", "nic", "ac", "net", "edu"} and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


@dataclass
class UrlAnalysisOutput:
    normalized_url: str
    hostname: str
    root_domain: str
    scheme: str
    ssrf_blocked: bool = False
    ssrf_reason: Optional[str] = None
    is_shortener: bool = False
    has_https: bool = False
    has_punycode: bool = False
    has_mixed_script: bool = False
    redirects: List[str] = field(default_factory=list)
    final_url: Optional[str] = None
    page_title: Optional[str] = None
    has_sensitive_form_fields: bool = False
    remote_probe_status: str = "not_run"
    indicators: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


async def analyze_url(raw_url: str, allow_remote_probe: bool = True) -> UrlAnalysisOutput:
    is_safe, normalized_url, ssrf_reason = validate_public_url_ssrf_safe(raw_url)
    parsed = urlparse(normalized_url)
    hostname = (parsed.hostname or "").lower().rstrip(".")
    scheme = parsed.scheme.lower()
    root_domain = _extract_registered_root(hostname) if hostname else ""

    output = UrlAnalysisOutput(
        normalized_url=normalized_url,
        hostname=hostname,
        root_domain=root_domain,
        scheme=scheme,
        ssrf_blocked=(not is_safe and ssrf_reason is not None and "SSRF" in ssrf_reason),
        ssrf_reason=ssrf_reason,
        has_https=(scheme == "https"),
    )

    if not hostname:
        output.indicators.append({
            "indicator_code": "URL_MALFORMED",
            "title": "Malformed or Missing Domain",
            "severity": "medium",
            "category": "url_structure",
            "observed_value": raw_url[:180],
            "why_it_matters": "Valid websites use a clear domain name. Malformed URLs can indicate obfuscation or broken links.",
            "source_engine": "scamnex_url_rules",
        })
        return output

    if output.ssrf_blocked:
        output.remote_probe_status = "blocked_ssrf"
        output.indicators.append({
            "indicator_code": "URL_INTERNAL_SSRF_TARGET",
            "title": "Internal / Private Network Address Blocked",
            "severity": "high",
            "category": "security_policy",
            "observed_value": hostname,
            "why_it_matters": ssrf_reason or "URL points to a private, loopback, or cloud metadata endpoint rather than a public website.",
            "source_engine": "scamnex_ssrf_guard",
        })
        return output

    # 1. Non-HTTPS check
    if scheme != "https":
        output.indicators.append({
            "indicator_code": "URL_NO_HTTPS",
            "title": "Unencrypted HTTP Connection",
            "severity": "medium",
            "category": "transport_security",
            "observed_value": scheme,
            "why_it_matters": "Legitimate banking, payment, and login pages enforce HTTPS encryption. Entering sensitive data on plain HTTP is unsafe.",
            "source_engine": "scamnex_url_rules",
        })

    # 2. Punycode / Homograph check
    if "xn--" in hostname:
        output.has_punycode = True
        output.indicators.append({
            "indicator_code": "URL_PUNYCODE_HOMOGRAPH",
            "title": "Punycode / Internationalized Domain Detected",
            "severity": "high",
            "category": "homograph",
            "observed_value": hostname,
            "why_it_matters": "Attackers register visually similar non-ASCII characters (encoded as xn-- punycode) to imitate well-known brands.",
            "source_engine": "scamnex_url_rules",
        })

    if any(ord(ch) > 127 for ch in raw_url):
        output.has_mixed_script = True
        output.indicators.append({
            "indicator_code": "URL_NON_ASCII_HOMOGRAPH",
            "title": "Non-ASCII / Lookalike Characters in URL",
            "severity": "high",
            "category": "homograph",
            "observed_value": hostname,
            "why_it_matters": "Lookalike Unicode glyphs can make a malicious website appear identical to a trusted domain.",
            "source_engine": "scamnex_url_rules",
        })

    # 3. Userinfo '@' credential obfuscation
    if "@" in parsed.netloc:
        output.indicators.append({
            "indicator_code": "URL_AT_OBFUSCATION",
            "title": "Deceptive '@' Symbol in URL Authority",
            "severity": "critical",
            "category": "obfuscation",
            "observed_value": parsed.netloc[:120],
            "why_it_matters": "Everything before '@' in a URL authority is ignored by browsers as a username while navigating to the real host after '@'.",
            "source_engine": "scamnex_url_rules",
        })

    # 4. Raw IP literal host
    if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", hostname):
        output.indicators.append({
            "indicator_code": "URL_RAW_IP_HOST",
            "title": "Direct IP Address Used Instead of Domain Name",
            "severity": "high",
            "category": "url_structure",
            "observed_value": hostname,
            "why_it_matters": "Legitimate consumer services rarely ask users to log in or pay via a raw numeric IP address.",
            "source_engine": "scamnex_url_rules",
        })

    # 5. Shortened URL detection
    if hostname in URL_SHORTENERS or root_domain in URL_SHORTENERS:
        output.is_shortener = True
        output.indicators.append({
            "indicator_code": "URL_SHORTENER",
            "title": "Shortened URL Hides True Destination",
            "severity": "medium",
            "category": "redirect_risk",
            "observed_value": hostname,
            "why_it_matters": "URL shorteners conceal the final website domain, a common technique in SMS and WhatsApp phishing campaigns.",
            "source_engine": "scamnex_url_rules",
        })

    # 6. Suspicious TLD & excessive subdomains
    tld = hostname.rsplit(".", 1)[-1] if "." in hostname else ""
    if tld in SUSPICIOUS_TLDS:
        output.indicators.append({
            "indicator_code": "URL_HIGH_ABUSE_TLD",
            "title": f"High-Risk / Frequently Abused Top-Level Domain (.{tld})",
            "severity": "medium",
            "category": "domain_reputation",
            "observed_value": f".{tld}",
            "why_it_matters": f"Low-cost disposable TLDs such as .{tld} are disproportionately used in short-lived phishing and scam campaigns.",
            "source_engine": "scamnex_url_rules",
        })

    labels = [l for l in hostname.split(".") if l]
    if len(labels) >= 4:
        output.indicators.append({
            "indicator_code": "URL_EXCESSIVE_SUBDOMAINS",
            "title": "Unusually Deep Subdomain Nesting",
            "severity": "medium",
            "category": "url_structure",
            "observed_value": hostname,
            "why_it_matters": "Phishers stack trusted brand keywords into subdomains (e.g., sbi-login.verify.example.xyz) while controlling only the outer domain.",
            "source_engine": "scamnex_url_rules",
        })

    # 7. Brand impersonation & typosquatting
    host_no_tld = root_domain.split(".")[0] if root_domain else hostname
    for brand, official_domains in PROTECTED_BRANDS.items():
        if root_domain in official_domains or any(hostname.endswith("." + d) for d in official_domains):
            continue
        if brand in hostname:
            output.indicators.append({
                "indicator_code": "URL_BRAND_IMPERSONATION",
                "title": f"Possible Brand Impersonation ({brand.upper()})",
                "severity": "high",
                "category": "brand_impersonation",
                "observed_value": hostname,
                "why_it_matters": f"The URL references '{brand}' but is not hosted on an official verified domain ({', '.join(official_domains)}).",
                "source_engine": "scamnex_brand_guard",
            })
            break
        if len(brand) >= 4 and len(host_no_tld) >= 4:
            dist = _levenshtein(host_no_tld, brand)
            if 1 <= dist <= 2 and abs(len(host_no_tld) - len(brand)) <= 2:
                output.indicators.append({
                    "indicator_code": "URL_TYPOSQUATTING",
                    "title": f"Potential Typosquatting Domain Similar to '{brand}'",
                    "severity": "high",
                    "category": "typosquatting",
                    "observed_value": f"{hostname} (edit distance {dist} from '{brand}')",
                    "why_it_matters": "Domains differing by one or two letters from well-known brands are frequently created to trap mistyped clicks.",
                    "source_engine": "scamnex_brand_guard",
                })
                break

    # 8. Suspicious path / query keywords
    full_path_query = f"{parsed.path}?{parsed.query}".lower()
    matched_kw = [kw for kw in SUSPICIOUS_PATH_KEYWORDS if kw in full_path_query]
    if matched_kw:
        output.indicators.append({
            "indicator_code": "URL_SUSPICIOUS_KEYWORDS",
            "title": "Phishing-Associated Terms in URL Path or Parameters",
            "severity": "medium",
            "category": "phishing_pattern",
            "observed_value": ", ".join(matched_kw[:6]),
            "why_it_matters": "URL paths containing urgent verification, KYC, challan, or reward terms often belong to credential-harvesting pages.",
            "source_engine": "scamnex_url_rules",
        })

    if parsed.path.lower().endswith(".apk"):
        output.indicators.append({
            "indicator_code": "URL_DIRECT_APK_DOWNLOAD",
            "title": "Direct Android APK Executable Download Link",
            "severity": "critical",
            "category": "malware_risk",
            "observed_value": parsed.path,
            "why_it_matters": "Scammers distribute malicious banking trojans and spyware as direct `.apk` downloads masquerading as KYC, courier, or government apps.",
            "source_engine": "scamnex_url_rules",
        })
        if any(tok in raw_url.lower() for tok in ("gov", "kisan", "challan", "kyc", "bank", "post", "tax")):
            output.indicators.append({
                "indicator_code": "URL_IMPERSONATED_GOV_OR_BANK_APK",
                "title": "Unofficial APK Impersonates Government or Financial Service",
                "severity": "high",
                "category": "brand_impersonation",
                "observed_value": hostname + parsed.path,
                "why_it_matters": "Official Indian government (.gov.in) and banking apps are distributed through verified app stores, never as direct APK links on third-party domains.",
                "source_engine": "scamnex_brand_guard",
            })

    # 9. Isolated SSRF-safe server-side inspection (only if explicitly enabled & safe)
    if allow_remote_probe and settings.ALLOW_LIVE_REDIRECT_PROBE and not ssrf_reason:
        try:
            async with httpx.AsyncClient(
                timeout=httpx.Timeout(4.5, connect=2.5),
                follow_redirects=True,
                max_redirects=5,
                headers={"User-Agent": "SCAMNEX-Isolated-Inspector/1.0 (+no-cookies)"},
            ) as client:
                resp = await client.get(normalized_url)
                output.remote_probe_status = "executed"
                for hist in resp.history:
                    output.redirects.append(str(hist.url))
                output.final_url = str(resp.url)

                final_safe, _, final_reason = validate_public_url_ssrf_safe(output.final_url)
                if not final_safe:
                    output.indicators.append({
                        "indicator_code": "URL_REDIRECT_TO_INTERNAL",
                        "title": "Redirect Target Violates SSRF Network Policy",
                        "severity": "critical",
                        "category": "security_policy",
                        "observed_value": output.final_url,
                        "why_it_matters": final_reason or "Redirect chain attempted to reach an internal address.",
                        "source_engine": "scamnex_ssrf_guard",
                    })
                else:
                    if output.redirects:
                        final_host = (urlparse(output.final_url).hostname or "").lower()
                        if final_host and _extract_registered_root(final_host) != root_domain:
                            output.indicators.append({
                                "indicator_code": "URL_CROSS_DOMAIN_REDIRECT",
                                "title": "Cross-Domain Redirect Detected",
                                "severity": "medium",
                                "category": "redirect_risk",
                                "observed_value": f"{hostname} -> {final_host}",
                                "why_it_matters": "The link redirects users away from the initial domain to a different destination domain.",
                                "source_engine": "scamnex_isolated_probe",
                            })

                    ctype = resp.headers.get("content-type", "").lower()
                    if "text/html" in ctype and len(resp.text) < 500_000:
                        soup = BeautifulSoup(resp.text, "html.parser")
                        if soup.title and soup.title.string:
                            output.page_title = soup.title.string.strip()[:160]
                        pw_inputs = soup.find_all("input", {"type": re.compile("password", re.I)})
                        form_text = " ".join(
                            (inp.get("name", "") + " " + inp.get("placeholder", "")).lower()
                            for inp in soup.find_all("input")
                        )
                        if pw_inputs or any(k in form_text for k in ("otp", "cvv", "pin", "aadhaar", "pan", "card")):
                            output.has_sensitive_form_fields = True
                            output.indicators.append({
                                "indicator_code": "URL_SENSITIVE_FORM_DETECTED",
                                "title": "Page Requests Sensitive Credentials or Payment Inputs",
                                "severity": "medium",
                                "category": "credential_harvesting",
                                "observed_value": output.page_title or final_host,
                                "why_it_matters": "The inspected HTML includes password, PIN, OTP, card, or ID input fields—verify domain legitimacy carefully before submitting.",
                                "source_engine": "scamnex_isolated_probe",
                            })
        except Exception as exc:
            output.remote_probe_status = "unreachable"
            output.metadata["probe_note"] = f"Remote fetch did not complete ({type(exc).__name__}); static URL checks completed."
    else:
        output.remote_probe_status = "skipped_or_offline"

    # Parse query parameters for redirect lures
    qs = parse_qs(parsed.query)
    for k in ("redirect", "next", "url", "target", "return", "u"):
        if k in qs:
            output.indicators.append({
                "indicator_code": "URL_OPEN_REDIRECT_PARAM",
                "title": "Nested Redirect Parameter in URL Query",
                "severity": "low",
                "category": "redirect_risk",
                "observed_value": f"{k}={qs[k][0][:100]}",
                "why_it_matters": "Query parameters carrying another URL can be abused to bounce users from a trusted domain to a scam landing page.",
                "source_engine": "scamnex_url_rules",
            })
            break

    output.metadata.update({
        "hostname": hostname,
        "root_domain": root_domain,
        "scheme": scheme,
        "tld": tld,
        "is_shortener": output.is_shortener,
        "has_https": output.has_https,
        "has_punycode": output.has_punycode,
        "redirects": output.redirects,
        "final_url": output.final_url,
        "page_title": output.page_title,
        "remote_probe_status": output.remote_probe_status,
    })
    return output
