import hashlib
import ipaddress
import re
import socket
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, Tuple
from urllib.parse import urlparse

import bcrypt
import jwt

from app.core.config import get_settings

settings = get_settings()

# Blocked hostnames & networks for strict SSRF protection
BLOCKED_HOSTNAMES = {
    "localhost",
    "localhost.localdomain",
    "127.0.0.1",
    "0.0.0.0",
    "::1",
    "metadata.google.internal",
    "metadata.goog",
    "169.254.169.254",
    "100.100.100.200",
}

SENSITIVE_PATTERNS = [
    (re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"), "[REDACTED-ID-12]"),
    (re.compile(r"\b\d{13,19}\b"), "[REDACTED-CARD-NUM]"),
    (re.compile(r"(?i)(upi\s*pin|atm\s*pin|mpin|cvv)\s*[:=\-]?\s*\d{3,6}"), "[REDACTED-PIN]"),
    (re.compile(r"(?i)(otp)\s*[:=\-]?\s*\d{4,8}"), "[REDACTED-OTP]"),
]


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(user_id: str, email: str, role: str, expires_delta: Optional[timedelta] = None) -> str:
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()


def mask_sensitive_preview(text: str, max_len: int = 240) -> str:
    cleaned = text.strip()
    for pattern, replacement in SENSITIVE_PATTERNS:
        cleaned = pattern.sub(replacement, cleaned)
    if len(cleaned) > max_len:
        return cleaned[: max_len - 3] + "..."
    return cleaned


def mask_identifier_for_public(identifier: str, indicator_type: str = "unknown") -> str:
    """Anonymize private phone numbers, emails, or personal UPI handles before any public display."""
    val = identifier.strip()
    if indicator_type == "phone_masked" or re.fullmatch(r"\+?\d[\d\s\-]{7,15}", val):
        digits = re.sub(r"\D", "", val)
        if len(digits) >= 6:
            return f"{digits[:2]}****{digits[-4:]}"
        return "****"
    if "@" in val and "://" not in val:
        local, _, domain = val.partition("@")
        if len(local) <= 2:
            return f"**@{domain}"
        return f"{local[:2]}***@{domain}"
    return val[:120]


def sanitize_text_input(text: str, max_length: int = 25000) -> str:
    if not isinstance(text, str):
        return ""
    # Strip ASCII control characters except tab/newline/carriage-return
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    return cleaned.strip()[:max_length]


NAT64_PREFIX = ipaddress.IPv6Network("64:ff9b::/96")


def is_ip_disallowed(ip_str: str) -> bool:
    try:
        ip_obj = ipaddress.ip_address(ip_str)
        if isinstance(ip_obj, ipaddress.IPv6Address):
            if ip_obj.ipv4_mapped is not None:
                ip_obj = ip_obj.ipv4_mapped
            elif ip_obj in NAT64_PREFIX:
                ip_obj = ipaddress.IPv4Address(int(ip_obj) & 0xFFFFFFFF)
        return (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        )
    except ValueError:
        return True


def validate_public_url_ssrf_safe(raw_url: str) -> Tuple[bool, str, Optional[str]]:
    """
    Validates a URL and ensures it cannot target localhost, private subnets,
    link-local ranges, or cloud metadata endpoints (SSRF protection).
    Returns: (is_safe_for_remote_probe, normalized_url_or_error, reason)
    """
    candidate = raw_url.strip()
    if not candidate:
        return False, "", "Empty URL supplied."
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://", candidate):
        candidate = "https://" + candidate

    parsed = urlparse(candidate)
    if parsed.scheme.lower() not in ("http", "https"):
        return False, candidate, f"Blocked non-HTTP(S) scheme '{parsed.scheme}'."

    hostname = (parsed.hostname or "").strip().lower().rstrip(".")
    if not hostname:
        return False, candidate, "URL is missing a valid hostname."

    if hostname in BLOCKED_HOSTNAMES or hostname.endswith((".local", ".internal", ".localhost", ".lan", ".home")):
        return False, candidate, f"Blocked internal or restricted hostname '{hostname}' (SSRF policy)."

    # Direct IP literal check
    try:
        ipaddress.ip_address(hostname)
        if is_ip_disallowed(hostname):
            return False, candidate, f"Blocked private/reserved/loopback IP '{hostname}' (SSRF policy)."
    except ValueError:
        # Hostname: resolve DNS safely and inspect all returned IPs
        try:
            addr_info = socket.getaddrinfo(hostname, None, proto=socket.IPPROTO_TCP)
            for item in addr_info:
                resolved_ip = item[4][0]
                if is_ip_disallowed(resolved_ip):
                    return (
                        False,
                        candidate,
                        f"Blocked target '{hostname}' resolving to internal/private IP {resolved_ip} (SSRF policy).",
                    )
        except socket.gaierror:
            # Unresolvable domain: safe from local SSRF, though cannot probe remotely
            return True, candidate, "Domain did not resolve in DNS."

    return True, candidate, None
