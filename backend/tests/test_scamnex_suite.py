import io
import os
import sys
from datetime import date

import pytest
import qrcode
from fastapi.testclient import TestClient

# Ensure backend/ is importable regardless of pytest invocation path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_scamnex.db")
os.environ.setdefault("ALLOW_LIVE_REDIRECT_PROBE", "false")

from app.core.database import Base, engine, SessionLocal
from app.core.rate_limit import rate_limiter
from app.core.security import validate_public_url_ssrf_safe
from app.main import app
from app.services.seed_service import seed_database


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

    with TestClient(app) as c:
        yield c

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("test_scamnex.db"):
        try:
            os.remove("test_scamnex.db")
        except OSError:
            pass


@pytest.fixture(autouse=True)
def clear_rate_limits():
    rate_limiter.reset()


def _login(client: TestClient, email: str, password: str) -> str:
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def test_ssrf_protection_blocks_internal_targets():
    for bad_url in [
        "http://127.0.0.1:8000/admin",
        "http://localhost/secret",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5/internal",
        "http://192.168.1.1/router",
        "http://[64:ff9b::7f00:1]/admin",
        "file:///etc/passwd",
    ]:
        safe, _, reason = validate_public_url_ssrf_safe(bad_url)
        assert safe is False
        assert reason is not None


def test_url_typosquatting_and_shortener_and_apk_detection(client: TestClient):
    # Typosquatted / impersonated bank URL
    r1 = client.post("/api/v1/scan/url", json={
        "url": "http://sbi-kyc-update.account-verify.xyz/pan-update",
        "allow_external_lookup": False,
    })
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["verdict"] in ("High Risk", "Suspicious")
    assert d1["risk_score"] >= 35
    codes = {e["indicator_code"] for e in d1["evidence"]}
    assert "URL_BRAND_IMPERSONATION" in codes
    assert "URL_HIGH_ABUSE_TLD" in codes
    assert "URL_NO_HTTPS" in codes

    # Direct APK download
    r2 = client.post("/api/v1/scan/url", json={"url": "https://gov-scheme-reward.top/PM-Kisan.apk"})
    assert r2.status_code == 200
    assert r2.json()["verdict"] == "High Risk"

    # Shortened URL
    r3 = client.post("/api/v1/scan/url", json={"url": "https://bit.ly/demo-track-parcel"})
    assert r3.status_code == 200
    assert any(e["indicator_code"] == "URL_SHORTENER" for e in r3.json()["evidence"])


def test_realistic_indian_scam_messages_and_multilingual_support(client: TestClient):
    # 1. Fake bank KYC SMS
    r_kyc = client.post("/api/v1/scan/message", json={
        "message": "Dear Customer, your SBI bank account KYC is suspended today. Update PAN immediately at http://bit.ly/sbi-kyc-demo within 2 hours.",
        "platform": "sms",
        "language": "en",
    })
    assert r_kyc.status_code == 200
    assert r_kyc.json()["verdict"] in ("High Risk", "Suspicious")

    # 2. Suspicious delivery notification
    r_del = client.post("/api/v1/scan/message", json={
        "message": "IndiaPost parcel held at warehouse due to incomplete address. Pay Rs. 25 redelivery fee at https://indiapost-track.top",
        "platform": "sms",
    })
    assert r_del.status_code == 200
    assert r_del.json()["risk_score"] >= 35

    # 3. Fake job recruitment message
    r_job = client.post("/api/v1/scan/message", json={
        "message": "Earn Rs. 5,000 daily from home by liking YouTube videos! Pay Rs. 999 registration fee to Telegram receptionist now.",
        "platform": "whatsapp",
    })
    assert r_job.status_code == 200
    assert r_job.json()["verdict"] in ("High Risk", "Suspicious")

    # 4. UPI collect-request deception in Tanglish
    r_upi = client.post("/api/v1/scan/message", json={
        "message": "Ungalukku Rs. 4,500 cashback kidaikka udane QR scan panni UPI PIN enter pannunga!",
        "platform": "whatsapp",
        "language": "ta",
    })
    assert r_upi.status_code == 200
    d_upi = r_upi.json()
    assert d_upi["verdict"] == "High Risk"
    assert d_upi["localized_explanation"] is not None and len(d_upi["localized_explanation"]) > 20

    # 5. Fake prize message
    r_prize = client.post("/api/v1/scan/message", json={
        "message": "Congratulations! You have won KBC lucky draw Rs. 25,00,000! Pay Rs. 3,500 GST processing fee to claim your prize today.",
        "platform": "whatsapp",
    })
    assert r_prize.status_code == 200
    assert r_prize.json()["verdict"] in ("High Risk", "Suspicious")


def test_legitimate_messages_avoid_false_positives_and_never_claim_100_safe(client: TestClient):
    legit_cases = [
        "Hello team, please find the agenda for tomorrow's quarterly product architecture review meeting at 10:30 AM.",
        "Your library book 'Introduction to Cryptography' is due next Tuesday. Visit the campus desk if you wish to renew it.",
    ]
    for txt in legit_cases:
        r = client.post("/api/v1/scan/universal", json={"content": txt})
        assert r.status_code == 200
        data = r.json()
        assert data["verdict"] == "No Known Threat Detected"
        assert data["risk_score"] < 15
        assert "is 100% safe" not in data["summary_explanation"].lower()
        assert "is completely safe" not in data["summary_explanation"].lower()


def test_email_analyzer_auth_transparency(client: TestClient):
    # Without headers: must NOT claim SPF/DKIM/DMARC passed
    r_no_hdr = client.post("/api/v1/scan/email", json={
        "raw_email_or_body": "Your SBI account will be blocked. Share OTP to cancel debit.",
        "sender_display_name": "SBI Fraud Desk",
        "sender_address": "sbi.alerts.desk@gmail.com",
        "reply_to": "collector@proton.me",
        "subject": "Urgent Account Block Notice",
        "attachment_names": ["KYC_Form.apk"],
    })
    assert r_no_hdr.status_code == 200
    d = r_no_hdr.json()
    assert d["verdict"] == "High Risk"
    assert d["extracted_metadata"]["headers_supplied"] is False
    assert "Not available" in d["extracted_metadata"]["auth_results"]["SPF"]
    codes = {e["indicator_code"] for e in d["evidence"]}
    assert "EMAIL_REPLY_TO_MISMATCH" in codes
    assert "EMAIL_BRAND_ON_FREE_WEBMAIL" in codes
    assert "EMAIL_RISKY_ATTACHMENT" in codes


def test_qr_decoding_and_file_validation(client: TestClient):
    # 1. Invalid file upload (malicious HTML pretending to be PNG) must be rejected
    r_bad = client.post(
        "/api/v1/scan/image",
        files={"file": ("payload.png", b"<html><script>alert(1)</script></html>", "image/png")},
    )
    assert r_bad.status_code == 400

    # 2. Generate real UPI QR PNG and upload to /api/v1/scan/qr
    qr_img = qrcode.make("upi://pay?pa=refund-trap@okicici&pn=FakeSupport&am=4999&cu=INR")
    buf = io.BytesIO()
    qr_img.save(buf, format="PNG")
    buf.seek(0)

    r_qr = client.post(
        "/api/v1/scan/qr",
        files={"file": ("upi_qr.png", buf.getvalue(), "image/png")},
        data={"language": "en", "allow_external_lookup": "false"},
    )
    assert r_qr.status_code == 200
    dq = r_qr.json()
    assert dq["verdict"] in ("High Risk", "Suspicious")
    assert any("upi://pay" in p for p in dq["extracted_metadata"]["qr_payloads"])
    assert any(e["indicator_code"] == "QR_UPI_PAYMENT_INITIATOR" for e in dq["evidence"])


def test_auth_rbac_privacy_and_moderation_workflow(client: TestClient):
    # Register new user
    reg = client.post("/api/v1/auth/register", json={
        "email": "testcitizen@example.org",
        "password": "StrongPassword!2026",
        "full_name": "Priya Sundar",
        "preferred_language": "ta",
    })
    assert reg.status_code == 201
    user_token = reg.json()["access_token"]
    user_headers = {"Authorization": f"Bearer {user_token}"}

    # External lookup skipped when consent=False
    scan = client.post(
        "/api/v1/scan/url",
        headers=user_headers,
        json={"url": "https://example.com", "allow_external_lookup": False},
    )
    assert scan.status_code == 200
    scan_id = scan.json()["scan_id"]
    assert all(
        s["status"] in ("executed", "skipped_no_consent", "unavailable")
        for s in scan.json()["source_transparency"]
    )
    assert any(s["status"] == "skipped_no_consent" for s in scan.json()["source_transparency"])

    # Normal user blocked from admin endpoints (403)
    r_forbidden = client.get("/api/v1/admin/overview", headers=user_headers)
    assert r_forbidden.status_code == 403

    # Register another user and verify private scan isolation (403)
    reg2 = client.post("/api/v1/auth/register", json={
        "email": "otheruser@example.org",
        "password": "StrongPassword!2026",
        "full_name": "Other Citizen",
    })
    other_headers = {"Authorization": f"Bearer {reg2.json()['access_token']}"}
    r_private = client.get(f"/api/v1/scans/{scan_id}", headers=other_headers)
    assert r_private.status_code == 403

    # Community threat report masks private phone number
    rep = client.post(
        "/api/v1/reports",
        headers=user_headers,
        json={
            "threat_category": "Bank impersonation",
            "indicator_type": "phone_masked",
            "submitted_identifier": "+91 9876543210",
            "description": "Caller impersonated bank fraud officer asking for OTP.",
            "observed_date": str(date.today()),
        },
    )
    assert rep.status_code == 201
    rep_data = rep.json()
    assert "9876543210" not in rep_data["masked_identifier"]
    assert rep_data["verification_status"] == "user_reported"

    # Moderator reviews report
    mod_token = _login(client, "moderator@scamnex.dev", "ScamnexMod#2026")
    mod_headers = {"Authorization": f"Bearer {mod_token}"}
    mod_patch = client.patch(
        f"/api/v1/admin/reports/{rep_data['id']}",
        headers=mod_headers,
        json={"verification_status": "independently_verified", "moderator_notes": "Confirmed impersonation script."},
    )
    assert mod_patch.status_code == 200
    assert mod_patch.json()["verification_status"] == "independently_verified"

    # Moderator cannot call Admin-only user management endpoint (403)
    assert client.get("/api/v1/admin/users", headers=mod_headers).status_code == 403

    # Admin can access audit logs & user management
    admin_token = _login(client, "admin@scamnex.dev", "ScamnexAdmin#2026")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    assert client.get("/api/v1/admin/users", headers=admin_headers).status_code == 200
    assert client.get("/api/v1/admin/audit-logs", headers=admin_headers).status_code == 200


def test_emergency_guidance_never_asks_for_credentials(client: TestClient):
    r = client.post("/api/v1/emergency-guidance", json={
        "incident_type": "UPI Collect Scam",
        "money_lost": True,
        "shared_otp_or_pin": True,
        "installed_remote_app": True,
        "country": "India",
    })
    assert r.status_code == 200
    body = r.json()
    assert "cannot reverse payments" in body["disclaimer"].lower()
    joined = " ".join(s["action"] for s in body["immediate_steps"])
    assert "1930" in joined
    assert "cybercrime.gov.in" in joined
