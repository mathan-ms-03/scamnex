# SCAMNEX API & Security Reference

Base URL: `/api/v1` (Interactive OpenAPI Swagger UI served at `/docs`).

## Authentication & RBAC
- `POST /api/v1/auth/register` — Register citizen account (bcrypt cost 12 + JWT HS256).
- `POST /api/v1/auth/login` — Authenticate and receive bearer token.
- `GET /api/v1/auth/me` — Fetch active profile & privacy settings.
- `POST /api/v1/auth/logout` — Record logout audit event.

## Scanning & Investigations
- `POST /api/v1/scan/universal` — Auto-detects URL, message, email, job offer, payment request, or UPI URI.
- `POST /api/v1/scan/url` — SSRF-safe URL structure, punycode, typosquatting, shortener & isolated probe.
- `POST /api/v1/scan/message` — Multilingual social engineering & phishing inspection (`en`, `ta`, `tanglish`, `hi`).
- `POST /api/v1/scan/email` — Sender spoofing, Reply-To mismatch, risky attachment & header-authenticated SPF/DKIM/DMARC.
- `POST /api/v1/scan/image` — Multipart JPG/PNG/WEBP upload (`<=8MB`), magic-byte validation, EXIF check, local OCR & QR extraction.
- `POST /api/v1/scan/qr` & `POST /api/v1/scan/qr/payload` — Safe QR decoding + UPI payment URI safety warnings.
- `GET /api/v1/scans`, `GET /api/v1/scans/{id}`, `DELETE /api/v1/scans/{id}` — Ownership-protected scan history & deletion.
- `POST /api/v1/scans/{id}/save`, `GET /api/v1/investigations`, `POST /api/v1/scans/{id}/feedback` — Save notes & false-positive feedback.

## Dashboard, Intelligence, Education & Emergency
- `GET /api/v1/dashboard` — User scan metrics, 7-day timeline, risk distribution, and insights.
- `GET /api/v1/intelligence`, `GET /api/v1/intelligence/india`, `GET /api/v1/intelligence/upi-assistant`, `GET /api/v1/intelligence/graph`.
- `GET /api/v1/threats`, `POST /api/v1/reports`, `GET /api/v1/reports` — Anonymized community intelligence & duplicate detection.
- `GET /api/v1/education`, `POST /api/v1/education/{slug}/progress`, `POST /api/v1/education/{slug}/quiz`.
- `GET /api/v1/profile`, `PATCH /api/v1/profile`, `POST /api/v1/profile/purge-expired`.
- `GET /api/v1/notifications`, `PATCH /api/v1/notifications/{id}/read`.
- `POST /api/v1/emergency-guidance` — Credential-free response checklist referencing RBI, Helpline 1930, and `cybercrime.gov.in`.

## Moderator & Admin Endpoints
- `GET /api/v1/admin/overview` (Moderator/Admin)
- `GET /api/v1/admin/reports`, `PATCH /api/v1/admin/reports/{id}` (Moderator/Admin)
- `GET /api/v1/admin/campaigns`, `POST /api/v1/admin/campaigns` (Moderator/Admin)
- `GET /api/v1/admin/rules`, `PATCH /api/v1/admin/rules/{id}` (Read: Mod/Admin, Write: Admin)
- `GET /api/v1/admin/feedback`, `GET /api/v1/admin/integrations` (Moderator/Admin)
- `GET /api/v1/admin/users`, `PATCH /api/v1/admin/users/{id}`, `GET /api/v1/admin/audit-logs` (Admin only)

## Security Safeguards Enforced
1. **SSRF Prevention**: `validate_public_url_ssrf_safe` resolves DNS and blocks `localhost`, loopback, RFC1918 private networks, link-local ranges, and cloud metadata endpoints (`169.254.169.254`) before any probe.
2. **Upload Hardening**: Enforces byte limits, validates true image structure via Pillow `verify()`, and rejects disguised HTML/script payloads.
3. **Privacy & Consent**: External threat intel APIs (`Safe Browsing`, `VirusTotal`, `URLScan`) execute ONLY when `allow_external_lookup=true` and server keys are configured.
4. **Zero Credential Collection**: SCAMNEX never asks for OTPs, UPI PINs, or banking passwords, and redacts sensitive numeric sequences from stored previews.
