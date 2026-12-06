import re
from dataclasses import dataclass, field
from email.parser import Parser
from email.policy import default
from email.utils import parseaddr
from typing import Any, Dict, List, Optional

from app.services.message_analyzer import analyze_message

FREE_WEBMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "yahoo.co.in", "outlook.com", "hotmail.com",
    "rediffmail.com", "proton.me", "protonmail.com", "aol.com", "mail.com", "yandex.com",
}

RISKY_ATTACHMENTS = {
    ".exe", ".scr", ".bat", ".cmd", ".js", ".vbs", ".ps1", ".hta",
    ".apk", ".iso", ".img", ".lnk", ".xlsm", ".docm", ".html", ".htm",
}

KNOWN_CORPORATE_BRANDS = {
    "sbi": "sbi.co.in",
    "hdfc": "hdfcbank.com",
    "icici": "icicibank.com",
    "axis": "axisbank.com",
    "paytm": "paytm.com",
    "amazon": "amazon.in",
    "flipkart": "flipkart.com",
    "microsoft": "microsoft.com",
    "google": "google.com",
    "income tax": "incometax.gov.in",
    "epfo": "epfindia.gov.in",
    "paypal": "paypal.com",
    "fedex": "fedex.com",
    "dhl": "dhl.com",
}


@dataclass
class EmailAnalysisOutput:
    sender_display_name: str = ""
    sender_address: str = ""
    sender_domain: str = ""
    reply_to_address: str = ""
    reply_to_domain: str = ""
    subject: str = ""
    headers_supplied: bool = False
    auth_results: Dict[str, str] = field(default_factory=dict)
    extracted_urls: List[str] = field(default_factory=list)
    likely_scam_category: str = "General Email Verification"
    indicators: List[Dict[str, Any]] = field(default_factory=list)


def _domain_of(email_addr: str) -> str:
    if "@" not in email_addr:
        return ""
    return email_addr.rsplit("@", 1)[-1].strip().lower().rstrip(">")


def _parse_auth_header(auth_header_val: str) -> Dict[str, str]:
    results: Dict[str, str] = {}
    lower = auth_header_val.lower()
    for proto in ("spf", "dkim", "dmarc"):
        m = re.search(rf"\b{proto}=(pass|fail|softfail|neutral|none|temperror|permerror)\b", lower)
        if m:
            results[proto.upper()] = m.group(1)
    return results


def analyze_email(
    raw_email_or_body: str,
    sender_address: Optional[str] = None,
    sender_display_name: Optional[str] = None,
    reply_to: Optional[str] = None,
    subject: Optional[str] = None,
    headers_text: Optional[str] = None,
    attachment_names: Optional[List[str]] = None,
) -> EmailAnalysisOutput:
    out = EmailAnalysisOutput()
    attachment_names = attachment_names or []

    # Combine supplied headers if raw email starts with RFC822 headers
    combined_headers = (headers_text or "").strip()
    body_text = raw_email_or_body

    if not combined_headers and re.match(r"^(?:from|received|return-path|subject|delivered-to):", raw_email_or_body.strip(), re.I):
        parts = re.split(r"\r?\n\r?\n", raw_email_or_body, maxsplit=1)
        combined_headers = parts[0]
        body_text = parts[1] if len(parts) > 1 else ""

    if combined_headers:
        out.headers_supplied = True
        msg = Parser(policy=default).parsestr(combined_headers + "\n\n")
        disp, addr = parseaddr(msg.get("From", ""))
        _, r_addr = parseaddr(msg.get("Reply-To", ""))
        out.sender_display_name = sender_display_name or disp
        out.sender_address = sender_address or addr
        out.reply_to_address = reply_to or r_addr
        out.subject = subject or str(msg.get("Subject", ""))

        auth_header = " ".join(msg.get_all("Authentication-Results", []) + msg.get_all("Received-SPF", []))
        if auth_header:
            out.auth_results = _parse_auth_header(auth_header)
            for proto, status in out.auth_results.items():
                if status in ("fail", "softfail", "permerror"):
                    out.indicators.append({
                        "indicator_code": f"EMAIL_{proto}_FAILED",
                        "title": f"Email Authentication Check Failed ({proto}: {status})",
                        "severity": "high",
                        "category": "email_authentication",
                        "observed_value": f"{proto}={status}",
                        "why_it_matters": f"Failed {proto} authentication in the supplied headers indicates the sender domain may have been spoofed.",
                        "source_engine": "scamnex_email_header_parser",
                    })
        else:
            out.auth_results = {"note": "Headers supplied did not contain Authentication-Results / Received-SPF records."}
    else:
        out.headers_supplied = False
        out.sender_display_name = sender_display_name or ""
        out.sender_address = sender_address or ""
        out.reply_to_address = reply_to or ""
        out.subject = subject or ""
        out.auth_results = {
            "SPF": "Not available (full email headers were not supplied)",
            "DKIM": "Not available (full email headers were not supplied)",
            "DMARC": "Not available (full email headers were not supplied)",
        }

    out.sender_domain = _domain_of(out.sender_address)
    out.reply_to_domain = _domain_of(out.reply_to_address)

    # 1. Reply-To mismatch
    if out.sender_domain and out.reply_to_domain and out.sender_domain != out.reply_to_domain:
        out.indicators.append({
            "indicator_code": "EMAIL_REPLY_TO_MISMATCH",
            "title": "Sender and Reply-To Domains Do Not Match",
            "severity": "high",
            "category": "email_spoofing",
            "observed_value": f"From: @{out.sender_domain} vs Reply-To: @{out.reply_to_domain}",
            "why_it_matters": "Attackers display a plausible From address while silently routing replies to a separate inbox they control.",
            "source_engine": "scamnex_email_rules",
        })

    # 2. Brand impersonation via display name or free webmail
    disp_lower = out.sender_display_name.lower()
    subj_lower = out.subject.lower()
    for brand, official_domain in KNOWN_CORPORATE_BRANDS.items():
        if (brand in disp_lower or brand in subj_lower) and out.sender_domain:
            if out.sender_domain in FREE_WEBMAIL_DOMAINS:
                out.indicators.append({
                    "indicator_code": "EMAIL_BRAND_ON_FREE_WEBMAIL",
                    "title": f"Official Brand '{brand.title()}' Sent From Free Webmail Provider",
                    "severity": "critical",
                    "category": "brand_impersonation",
                    "observed_value": f"{out.sender_display_name} <{out.sender_address}>",
                    "why_it_matters": f"Organizations like {brand.title()} send official communications from @{official_domain}, not free @{out.sender_domain} accounts.",
                    "source_engine": "scamnex_email_rules",
                })
                break
            if official_domain not in out.sender_domain:
                out.indicators.append({
                    "indicator_code": "EMAIL_BRAND_DOMAIN_MISMATCH",
                    "title": f"Display Name or Subject References '{brand.title()}' With Unrelated Sender Domain",
                    "severity": "high",
                    "category": "brand_impersonation",
                    "observed_value": f"Claimed '{brand.title()}' from @{out.sender_domain}",
                    "why_it_matters": "Display names are trivial to fake; always trust the domain after '@' rather than the friendly display name.",
                    "source_engine": "scamnex_email_rules",
                })
                break

    # 3. Risky attachment check based on metadata
    for fname in attachment_names:
        lower_f = fname.lower().strip()
        for ext in RISKY_ATTACHMENTS:
            if lower_f.endswith(ext):
                out.indicators.append({
                    "indicator_code": "EMAIL_RISKY_ATTACHMENT",
                    "title": f"High-Risk Attachment Extension ({ext})",
                    "severity": "critical" if ext in {".exe", ".apk", ".scr", ".ps1", ".hta", ".js", ".vbs"} else "high",
                    "category": "attachment_risk",
                    "observed_value": fname[:120],
                    "why_it_matters": f"Files ending in {ext} can execute code, install malware, or serve local phishing forms when opened.",
                    "source_engine": "scamnex_email_rules",
                })
                break

    # 4. Run social engineering + URL extraction across subject + body
    msg_analysis = analyze_message(f"{out.subject}\n{body_text}".strip(), platform="email")
    out.extracted_urls = msg_analysis.extracted_urls
    out.indicators.extend(msg_analysis.indicators)
    out.likely_scam_category = msg_analysis.likely_scam_category
    if not out.likely_scam_category or out.likely_scam_category == "No Known Scam Pattern":
        if any(i["category"] in {"email_spoofing", "brand_impersonation", "email_authentication"} for i in out.indicators):
            out.likely_scam_category = "Phishing and account takeover attempts"

    return out
