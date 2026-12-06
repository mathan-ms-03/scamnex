# SCAMNEX — Master Product & Engineering Specification
**Tagline:** *Detect. Understand. Stay Protected.*

> **Source Transparency Note:** No pre-existing local research report files were present in `c:\bharani` or uploaded in this session. Accordingly, Section 1 synthesizes verified official documentation and API specifications gathered for all six reference platforms (Bitdefender Scamio, Norton Genie, VirusTotal, Google Safe Browsing / Web Risk, URLScan.io, and Microsoft Defender SmartScreen), while Sections 2–11 unify those findings with the implemented SCAMNEX codebase in `c:\bharani` and clearly tag capabilities requiring commercial licensing or additional development.

---

## 1. Comparative Analysis of the Six Reference Platforms

### 1.1 Individual Platform Profiles (Verified Capabilities & Constraints)

| Platform | Primary Role | Verified Core Capabilities | API & Ecosystem Status | Key Restrictions / Gaps |
| :--- | :--- | :--- | :--- | :--- |
| **1. Bitdefender Scamio** | Consumer AI Scam Chatbot | Analyzes URLs, copied text/emails, uploaded screenshots, QR codes ("quishing"), and free-text scenario descriptions; integrates LLM + Bitdefender behavioral/pattern algorithms; gives clear actionable next steps; runs on Web, WhatsApp, Facebook Messenger, and Discord. Companion *Scam Protection Pro* adds regional scam trend alerts. | **No public developer API.** Consumer frontend only (requires Bitdefender account). Enterprise feeds exist separately under Bitdefender GravityZone & Bitdefender Threat Intelligence (commercial license). | Reactive/manual submission unless paired with OS endpoint suite; no public programmatic API to embed Scamio directly; cannot disinfect devices. |
| **2. Norton Genie** | AI Scam & Deepfake Assistant | Evaluates SMS, emails, URLs, and OCR/visual context from screenshots; explains *why* a message is manipulative; supports conversational follow-up Q&A; analyzes public English YouTube videos for AI deepfakes; available via Web, mobile apps, Norton 360, and embedded apps inside ChatGPT (`@Norton`) and Claude. | **No public developer API.** Capabilities are proprietary to Norton apps and closed AI assistant partnerships. | Closed ecosystem; deepfake detector focuses on public English videos; no standalone developer REST API; manual submission outside Norton 360. |
| **3. VirusTotal (API v3)** | Multi-Engine Threat Consensus & Graph | REST API v3 (`/api/v3/files`, `/urls`, `/domains`, `/ip_addresses`); aggregates 70+ AV/URL engine verdicts; provides passive DNS, WHOIS, SSL certificate history, file relationships, and (Premium) sandbox behavior, MITRE ATT&CK mapping, and YARA alerts. | **Public API v3** (4 req/min, 500 req/day, max 650 MB file) and **Enterprise/Premium API**. Quota inspection via `/api/v3/users/{id}/quotas`. | **Public API is strictly non-commercial** (prohibited in commercial SaaS/paid products). **All public submissions become accessible to the VT community**, creating severe PII/confidentiality risk if private URLs or documents are uploaded without consent. |
| **4. Google Safe Browsing (v4/v5) & Cloud Web Risk** | High-Scale URL Threat Lists | Checks URLs against malware, social engineering/phishing, and unwanted software lists; v5 adds Oblivious HTTP privacy improvements; Web Risk adds SLA-backed `uris.search`, `hashes.search`, `threatLists.computeDiff` local hash updates, ML heuristics, and submission APIs. | **Safe Browsing v4 (deprecated) / v5** is free for non-commercial use. **Google Cloud Web Risk** is the commercial tier (100k free `uris.search`/mo, then ~$0.50/1k calls; `computeDiff` downloads free). | **Safe Browsing v4/v5 strictly forbids commercial/revenue-generating use.** Raw `uris.search` sends queried URLs to Google unless using local hash prefix updates (`computeDiff` + `hashes.search`). |
| **5. URLScan.io** | Headless Browser Sandbox & Forensics | Executes URLs in a remote browser sandbox; captures live page **screenshots**, **DOM tree snapshots**, HTTP headers/cookies, redirects, requested domains, ASN/IP metadata, and brand-impersonation verdicts. Supports `public`, `unlisted`, and `private` visibility levels. | **Public & Pro REST API** (`POST /api/v1/scan/`, `GET /api/v1/result/{uuid}/`, `/api/v1/search/`) with `API-Key` header and `X-Rate-Limit` headers across visibility tiers. | `public` scans expose URLs, screenshots, and DOM to everyone; `unlisted` exposes to Pro subscribers; only `private` protects confidential submissions (strictly quota-capped on free tiers). |
| **6. Microsoft Defender SmartScreen** | OS & Browser Inline Protection | Deep Windows (`smartscreen.exe` + filter drivers) and Microsoft Edge web/download reputation engine; inspects URLs, phishing history, SSL validity, SHA-256 prevalence, and Authenticode digital signatures; interrupts unsafe downloads/sites before execution. | **Consumer `smartscreen.microsoft.com` endpoints are proprietary/closed.** Enterprise programmatic access exists via **Defender for Endpoint (MDE)** (`GET /api/files/{id}`, Indicators API) and **Microsoft Defender Threat Intelligence (MDTI)** via Microsoft Graph (`/security/threatIntelligence/...`). | No open consumer API; enterprise APIs require MDE or MDTI licensing; Windows/Edge inline interception cannot be replicated by a standalone web app alone. |

---

### 1.2 Overlapping Functionality vs. Unique Platform Contributions

#### Overlapping Functionality (Unified into SCAMNEX Core)
1. **URL & Domain Phishing Evaluation** (All 6): Detecting known phishing hosts, unsafe redirects, SSL anomalies, and brand impersonation.
2. **Natural-Language & Social Engineering Analysis** (Scamio, Norton Genie): Identifying urgency, fear manipulation, impersonation, and financial extraction lures in texts/emails.
3. **Image / Screenshot OCR Inspection** (Scamio, Norton Genie): Extracting text from screenshots of SMS, chat bubbles, invoices, or emails.
4. **QR Code / Quishing Inspection** (Scamio, URLScan/SmartScreen downstream URL inspection): Decoding QR targets before opening them.
5. **Explainable User Guidance** (Scamio, Norton Genie): Giving non-technical explanations and next-step safety advice rather than raw hex/hash dumps.

#### Unique Capabilities Synthesized into SCAMNEX
- **From Bitdefender Scamio:** Multi-channel chat delivery pattern (WhatsApp/Messenger/Discord), free-form scenario descriptions, and regional scam radar alerts.
- **From Norton Genie:** Conversational follow-up Q&A on scan results, in-chat assistant integrations, and deepfake video scam verification *(planned phase)*.
- **From VirusTotal:** Multi-engine consensus transparency, passive DNS / domain relationships, and file hash reputation without uploading sensitive raw files publicly.
- **From Google Safe Browsing / Web Risk:** Privacy-preserving hash-prefix local list syncing (`computeDiff`) and clear non-commercial vs. commercial SLA boundaries.
- **From URLScan.io:** Isolated remote rendering screenshots, DOM form-field inspection, redirect-chain telemetry, and explicit `private` vs `public` submission privacy controls.
- **From Microsoft Defender SmartScreen:** File prevalence & publisher-trust concepts, inline browser-extension warning experience *(planned phase)*, and infrastructure host-pair relationship graphs.
- **SCAMNEX Original Differentiators (Independent Development):**
  - Dedicated **India Digital Scam Intelligence Engine** (15 localized categories + RBI-grounded **UPI Safety Assistant** + **1930 / cybercrime.gov.in** emergency workflow).
  - **Multilingual Indian Analysis** (English, Tamil `தமிழ்`, Tanglish, Hindi).
  - **Strict Separation of Risk Score (`0–100`) vs. Evidence Confidence (`Low`/`Medium`/`High`)** and prohibition on `"100% safe"` claims (reporting `"No Known Threat Detected"`).
  - **Forensic Honesty Guardrails:** Explicitly distinguishes verified email headers (`SPF`/`DKIM`/`DMARC`) from pasted bodies/screenshots, and warns that payment screenshots never prove settlement.

---

## 2. Unified System Architecture

```mermaid
flowchart LR
    U["User / Citizen / Analyst"] --> FE["Next.js App Router UI (Dark/Light, EN/TA/Tanglish/HI)"]
    FE --> API["FastAPI REST API (/api/v1) + JWT + RBAC + Rate Limiter"]
    API --> VAL["Sanitizer, Upload Magic-Byte Check & SSRF Guard"]
    VAL --> ENG["Independent Deterministic Analyzers"]
    ENG --> URL["URL / Typosquat / Punycode / Probe"]
    ENG --> MSG["Multilingual NLP & India Pattern Rules"]
    ENG --> EML["Email Header SPF/DKIM/DMARC & Spoof"]
    ENG --> IMG["Pillow EXIF + RapidOCR + OpenCV QR / UPI URI"]
    API --> CONSENT{"User Consented to External Lookup?"}
    CONSENT -- "Yes + Key Configured" --> EXT["Google Safe Browsing/Web Risk, VirusTotal, URLScan"]
    CONSENT -- "No / Unconfigured" --> SKIP["Logged Skipped/Unavailable (No Fake Hits)"]
    ENG --> AI["Google Gemini Structured AI (or Deterministic Fallback)"]
    EXT --> SCORE["10-Step Explainable Scoring & Storyboard Engine"]
    AI --> SCORE
    SKIP --> SCORE
    SCORE --> DB["PostgreSQL / Supabase (RLS + Retention) or Local SQLite"]
```

---

## 3. Complete Page-by-Page Application Structure

Status legend:
- **[Built]** = Implemented and verified in `c:\bharani`.
- **[Planned]** = Specified for roadmap expansion (`[Requires Additional Development / Integration]`).

### 3.1 Public Pages
1. `/` — **Landing Page** `[Built]`: Hero (*"Think Before You Trust. Detect Before You Click."*), interactive 5-node pentagon `<HeroShieldVisual />`, labeled demonstration intelligence cards, 10-step methodology overview, 6 scanning modalities, explainable AI preview, India protection & bilingual awareness highlights, FAQ, and official 1930 footer.
2. `/how-it-works` — **How SCAMNEX Works** `[Built]`: 10-step processing pipeline, SSRF isolation guarantees, and honest forensic limitations.
3. `/threat-intelligence` — **Public Threat Intelligence** `[Built]`: Interactive Relationship Graph, clearly labeled demonstration campaigns vs verified indicators, and configured source catalog.
4. `/scam-library` — **Scam Awareness Library** `[Built]`: All 15 India Digital Scam Intelligence playbooks (EN/TA) + interactive RBI-grounded UPI Safety Assistant.
5. `/about` — **About SCAMNEX** `[Built]`: Mission, hybrid detection philosophy, privacy-by-design principles.
6. `/contact` — **Contact & Support** `[Built]`: Validated inquiry form + urgent redirect banner to Helpline 1930 / Emergency Assistant.
7. `/privacy` — **Privacy Policy** `[Built]`: Credential exclusion, consent-gated external APIs, configurable retention, and reporter anonymization.
8. `/terms` — **Terms & Conditions** `[Built]`: Decision-support boundaries, no payment-reversal/account-freeze capability disclaimer.
9. `/emergency` — **Immediate Response Assistant** `[Built]`: Credential-free triage generating tailored India 1930 / `cybercrime.gov.in` / bank / remote-app removal steps.
10. `/auth/login` & `/auth/register` — **Authentication** `[Built]`: JWT + bcrypt registration/login + RBAC evaluation demo sign-ins.

### 3.2 Authenticated Command Center Pages
1. `/dashboard` — **Main Dashboard** `[Built]`: Welcome header, prominent Universal *"What would you like to check?"* widget, KPIs (Total Scans, Threats Detected, Saved Investigations, Awareness Score), 7-day Recharts AreaChart timeline, Risk Distribution BarChart, Recent Investigations, Latest Intelligence, Recommended Lessons, Protection Insights.
2. `/scanner` — **Universal AI Scam Scanner** `[Built]`: Auto-detect mode across text/URL/email/image/QR with sample test-case chips, language selector, external consent toggle, and 10-step progress strip.
3. `/scanner/url` — **URL & Website Scanner** `[Built]`: Dedicated URL/website inspector.
4. `/scanner/message` — **Message & Social Engineering Scanner** `[Built]`: Platform selector (WhatsApp, SMS, Telegram, Instagram, Facebook, LinkedIn) + multilingual preservation.
5. `/scanner/email` — **Email Security Analyzer** `[Built]`: Display name, sender email, Reply-To, subject, optional raw RFC822 headers, and attachment filenames.
6. `/scanner/image` — **Image & Screenshot OCR Scanner** `[Built]`: JPG/PNG/WEBP upload (`<=8 MB`), OCR extraction, embedded QR detection, and forensic screenshot limitation box.
7. `/scanner/qr` — **QR & UPI Security Scanner** `[Built]`: Image QR decoder + direct `upi://pay` URI payload inspector.
8. `/intelligence` — **Scam Intelligence Explorer** `[Built]`: Relationship Graph + Anonymized Community Feed + India 15-Category & UPI Explorer + Community Threat Report submission form.
9. `/history` — **Scan History** `[Built]`: Verdict-filtered scan ledger with inspect & delete privacy actions.
10. `/investigations` & `/investigations/[id]` — **Saved Investigations & Full Report View** `[Built]`: Bookmarked cases, analyst notes, false-positive dispute button, full explainable breakdown.
11. `/awareness` — **Security Awareness Center** `[Built]`: Bilingual EN/TA modules (Beginner/Intermediate/Advanced) + graded quizzes updating Awareness Score.
12. `/profile` — **Personal Protection Profile** `[Built]`: Digital Safety Awareness Score (with educational disclaimer), 6-item interactive safety checklist, frequent scam exposure breakdown.
13. `/notifications` — **Notifications** `[Built]`: Scan alerts, moderation status notifications, read/unread state.
14. `/settings` — **Settings & Privacy Controls** `[Built]`: Dark/light theme, default language, default external lookup consent, store-raw-content toggle, retention slider (1–365 days), and one-click scan purge.
15. `/scanner/media` — **Deepfake Video/Audio & File Hash Inspector** `[Planned]`: Inspired by Norton Genie deepfake checks and VirusTotal/SmartScreen file hash checks.

### 3.3 Admin & Moderation Pages (RBAC Enforced)
1. `/admin` — **Admin Overview** `[Built]`: User/scan/report/FP counts, Recharts scam category chart, integration summary (`moderator` & `admin`).
2. `/admin/users` — **User & Role Management** `[Built]`: Promote/demote `user` / `moderator` / `admin` & activate/deactivate accounts (`admin` only).
3. `/admin/reports` — **Threat Report Moderation** `[Built]`: Transition reports across `user_reported`, `under_review`, `independently_verified`, `confirmed_authoritative`, `false_positive`, `rejected` with moderator rationale (`moderator` & `admin`).
4. `/admin/campaigns` — **Scam Campaign Management** `[Built]`: View and create campaigns (`moderator` & `admin`).
5. `/admin/rules` — **Detection Rule Management** `[Built]`: Inspect weights/severities (`moderator` & `admin`) and enable/disable rules (`admin` only).
6. `/admin/feedback` — **False-Positive Management** `[Built]`: Review user-disputed scan verdicts (`moderator` & `admin`).
7. `/admin/integrations` — **API Integration Status** `[Built]`: Live configuration state (`configured` vs `fallback`) and `api_integration_logs` telemetry without exposing secret keys (`moderator` & `admin`).
8. `/admin/audit-logs` — **Security Audit Logs** `[Built]`: Immutable log of logins, role edits, moderations, and rule changes (`admin` only).

---

## 4. Navigation & User Workflows

1. **Anonymous Quick Triage Flow:** Landing `/` -> Click `"SCAN A THREAT"` -> `/scanner` -> Paste URL/message or upload screenshot -> View 10-step explainable report -> Optionally open `/emergency` if already impacted.
2. **Authenticated Investigation Workflow:** `/auth/login` -> `/dashboard` -> Submit scan inside *"What would you like to check?"* -> Review `/investigations/[id]` -> Save with notes -> Flag false positive if inaccurate -> Manage retention/deletion in `/settings` or `/history`.
3. **Community Intelligence & Moderation Flow:** User submits indicator via `/intelligence` (`POST /api/v1/reports`) -> PII masked (`98****3210`) & SHA-256 duplicate-checked (`user_reported`) -> Moderator reviews on `/admin/reports` (`PATCH /api/v1/admin/reports/{id}`) -> Reporter receives notification + Audit log written -> Verified indicator appears in `/intelligence` Relationship Graph.
4. **Learning & Awareness Flow:** `/awareness` -> Filter level (`beginner`/`intermediate`/`advanced`) -> Toggle EN/TA -> Read labeled scam examples -> Submit quiz (`POST /api/v1/education/{slug}/quiz`) -> Recalculates `awareness_score` alongside `/profile` checklist.
5. **Omnichannel & Inline Protection Flow `[Planned]`:** Forward suspicious WhatsApp/Telegram messages to SCAMNEX Companion Bot OR receive inline browser-extension warning overlay before credential entry on lookalike domains.

---

## 5. Scanner Specifications & Input Contracts

| Scanner | Endpoint | Accepted Inputs | Deterministic & AI Processing | Security & Forensic Rules |
| :--- | :--- | :--- | :--- | :--- |
| **Universal Auto-Detect** | `POST /api/v1/scan/universal` | `content` (2–25,000 chars), `submitted_type`, `language`, `allow_external_lookup`, `store_evidence` | Classifies URL vs Email vs UPI URI vs Job Offer vs Payment Request vs Message, then dispatches to modality pipeline. | Strips control chars; redacts PIN/OTP/card patterns in stored previews. |
| **URL & Website** | `POST /api/v1/scan/url` | `url` (3–4,096 chars), `language`, `allow_external_lookup` | Parses scheme, host, root domain, TLD, subdomains, punycode, Unicode mixed script, `@` obfuscation, raw IP, shorteners, Levenshtein brand typosquatting, `.apk` downloads; isolated HTTP redirect/DOM form probe; consented GSB/VT/URLScan. | **SSRF Guard** blocks internal DNS/IPs before any probe; no cookies/scripts executed; external APIs disabled unless consented. |
| **Message & Social** | `POST /api/v1/scan/message` | `message`, `platform` (`whatsapp`, `sms`, `telegram`, `instagram`, `facebook`, `linkedin`), `language` | Evaluates EN/Tamil/Tanglish/Hindi rules (OTP/PIN harvest, UPI PIN-to-receive, KYC block, digital arrest, remote apps, courier fee, WFH/upfront fee, lottery, investment guarantees); extracts & checks embedded URLs and UPI IDs. | Preserves original text in `extracted_metadata`; separates detected language from explanation language. |
| **Email Security** | `POST /api/v1/scan/email` | `raw_email_or_body`, `sender_address`, `sender_display_name`, `reply_to`, `subject`, `headers_text`, `attachment_names[]` | Parses RFC822 headers (`From`, `Reply-To`, `Authentication-Results`, `Received-SPF`), flags brand on free webmail, Reply-To mismatch, risky extensions (`.exe`, `.apk`, `.ps1`, `.html`, etc.), and embedded social-engineering/URLs. | **Never fabricates SPF/DKIM/DMARC pass/fail** when `headers_text` is absent. |
| **Image & Screenshot OCR** | `POST /api/v1/scan/image` | Multipart `file` (`JPG`/`PNG`/`WEBP`, max 8 MB), `language`, `allow_external_lookup` | Pillow `verify()` + magic-byte validation, EXIF editing-software check, OpenCV QR detection, offline RapidOCR text extraction, message+URL scoring, payment-confirmation detection. | Rejects disguised HTML/executables (`HTTP 400`); appends explicit limitations stating payment screenshots do not prove settlement. |
| **QR & UPI Security** | `POST /api/v1/scan/qr`, `POST /api/v1/scan/qr/payload` | Image upload OR raw decoded string (`upi://pay?...` or URL) | Multi-QR OpenCV decoding; UPI parameter parser (`pa`, `pn`, `am`, `cu`, `tn`); flags preset amount/refund pretext; inspects QR URLs via URL Analyzer. | **Never auto-executes QR URLs or payment intents**; surfaces RBI UPI PIN warnings. |
| **File Hash & Deepfake `[Planned]`** | Future `/scan/file`, `/scan/media` | SHA-256 hash / safe sandbox binary / video URL | Hash lookup against commercial VT/MDTI/Bitdefender feeds + synthetic audio/video frame detector. | Never uploads confidential user files to public VT corpus. |

---

## 6. Result & Investigation Report Screen Specification

Every scan renders `<InvestigationReportView />` containing:
1. **Verdict Badge & Risk Meter:** Strictly one of `High Risk` (`65–100`), `Suspicious` (`35–64`), `Needs Verification` (`15–34`), or `No Known Threat Detected` (`0–14`).
2. **Independent Confidence Pill:** `Low` / `Medium` / `High` reflecting evidence completeness (e.g., email without raw headers caps confidence even if text signals exist).
3. **Plain-Language & Localized Explanation Cards:** Simultaneous English summary + user-selected `en` / `ta` / `tanglish` / `hi` narrative.
4. **Modality Alert Panels (Conditional):**
   - *UPI Payment URI Box:* `Payee VPA`, `Payee Name`, `Preset Amount`, RBI PIN-to-send warning.
   - *Email Auth Box:* Explicit `SPF`, `DKIM`, `DMARC` status (`pass`/`fail` or `Not available`).
   - *Screenshot Limitations Box:* Explains what visual evidence cannot prove.
5. **Evidence Breakdown List:** Each triggered indicator renders `title`, `severity`, `observed_value`, `why_it_matters`, `source_engine`, and `indicator_code`.
6. **Attack Storyboard Timeline:** Up to 4 ordered manipulation stages (`Initial Lure` -> `Psychological Pressure` -> `Deceptive Redirection` -> `Credential/Financial Extraction`).
7. **Source Transparency & 10-Step Audit Table:** Shows exact status (`executed`, `unavailable`, `skipped_no_consent`, `blocked_ssrf`) and timestamp for every analyzer and external API.
8. **Action Toolbar:** Save investigation + custom analyst notes, Flag False Positive, Recommended Actions, Relevant Safety Education + Official Links, and Emergency `1930` redirect.

---

## 7. Complete UI Component Inventory

### Implemented Components (`frontend/src/components/`)
- **Brand:** `ScamnexLogo` (`brand/ScamnexLogo.tsx`), `HeroShieldVisual` (`brand/HeroShieldVisual.tsx` — interactive 5-node pentagon network).
- **Navigation & Shell:** `PublicNavbar` (`layout/PublicNavbar.tsx`), `PublicFooter` (`layout/PublicFooter.tsx`), `CommandShell` (`layout/CommandShell.tsx` — top nav, collapsible desktop sidebar, mobile drawer, role-gated Admin links), `ThemeAndLanguageControls` (`layout/ThemeAndLanguageControls.tsx`), `AdminGate` (`layout/AdminGate.tsx`).
- **Scanners & Reports:** `UniversalScannerWidget` (`scanner/UniversalScannerWidget.tsx`), `InvestigationReportView` (`scanner/InvestigationReportView.tsx`).
- **Intelligence & Education:** `RelationshipGraphCanvas` (`intelligence/RelationshipGraphCanvas.tsx` — 3-column interactive SVG graph), `IndiaScamExplorer` (`intelligence/IndiaScamExplorer.tsx` — 15 categories + RBI UPI Safety Assistant).
- **Data Visualizations (`Recharts`):** 7-day `AreaChart` and Risk Distribution `BarChart` on `/dashboard`; Scam Category Distribution `BarChart` on `/admin`.

### Planned Expansion Components `[Requires Additional Development]`
- `LiveUrlSandboxViewer`: Displays `private` URLScan screenshot, DOM diff viewer, and HTTP waterfall inside `/scanner/url`.
- `ConversationalFollowupDrawer`: Norton Genie / Scamio-style contextual Q&A drawer anchored to a saved `scan_id`.
- `BrowserExtensionPopup` & `InlineWarningBanner`: Edge/Chrome extension UI modeled on SmartScreen inline blocking.
- `MediaDeepfakeTimeline`: Frame-level & audio-spectral confidence timeline for video/voice-note scams.

---

## 8. External API Mapping, Quotas & Commercial Licensing Matrix

| Feature | External Service | Backend Module | Free / Dev Behavior | Production / Commercial Licensing Requirement |
| :--- | :--- | :--- | :--- | :--- |
| **Contextual NLP, OCR Vision & Multilingual Explanations** | **Google Gemini API** (`GEMINI_API_KEY`) | `gemini_service.py` | Structured JSON reasoning when key set; deterministic rule explainer fallback when absent. | Commercial Gemini API billing tier with data-privacy zero-retention terms. |
| **URL Malware & Phishing List Check** | **Google Safe Browsing v5 / Cloud Web Risk** (`GOOGLE_SAFE_BROWSING_API_KEY`) | `threat_intel.py` | Non-commercial Safe Browsing lookup when consented; logged `unavailable` if unset. | **Must migrate to Google Cloud Web Risk** (`uris.search` / `computeDiff`) for any commercial/revenue-generating deployment. |
| **Multi-Vendor URL/Domain/Hash Consensus** | **VirusTotal API v3** (`VIRUSTOTAL_API_KEY`) | `threat_intel.py` | Read-only URL lookup (`GET /urls/{id}`, avoids auto-submitting private URLs); 4 req/min, 500/day public cap. | **Must purchase VirusTotal Enterprise/Premium API** for commercial SaaS; Public API forbids commercial use and exposes submitted artifacts publicly. |
| **Headless Sandbox Screenshots & DOM** | **URLScan.io** (`URLSCAN_API_KEY`) | `threat_intel.py` | Domain search (`/api/v1/search/?q=domain:...`) respects privacy when consented. | URLScan Pro/Team quota required for high-volume `visibility: private` active scans with screenshots & DOM snapshots. |
| **File Prevalence & Infrastructure Graphs** | **Microsoft Defender TI (MDTI) / MDE / Bitdefender TI** | *Planned adapter* | Not configured (proprietary SmartScreen & Scamio consumer endpoints unavailable). | Requires commercial MDTI / Microsoft Graph Security or Bitdefender Threat Intelligence license. |

---

## 9. Independent Development vs. Unavailable / Restricted Capabilities

### Features Requiring Independent SCAMNEX Development
1. **Deterministic Security Engines** (already built in `backend/app/services/`): SSRF guard, typosquatting edit-distance engine, punycode/homograph detector, email header parser, OpenCV QR + UPI URI parser, RapidOCR offline extraction.
2. **India Scam Intelligence & Bilingual Safety**: 15 localized Indian scam playbooks, Tanglish/Tamil/Hindi patterns, RBI UPI Safety Assistant, and 1930 emergency workflow.
3. **Scam Relationship Intelligence Graph & Moderated Reporting**: PII masking, duplicate aggregation, verification tier governance (`user_reported` -> `independently_verified` -> `confirmed_authoritative`).
4. **Conversational Follow-up & Domain-Age WHOIS Enrichment `[Planned]`**: Follow-up chat anchored to scan evidence + RDAP/WHOIS age lookup.

### Unavailable or Restricted Capabilities (Explicit Boundaries)
- **Bitdefender Scamio & Norton Genie APIs:** No public developer APIs exist; SCAMNEX implements equivalent multi-modal capabilities natively rather than wrapping their services.
- **Microsoft Defender SmartScreen Consumer Endpoints:** Closed proprietary Edge/Windows protocols; OS-level file execution blocking cannot occur from a web browser without a native desktop agent or browser extension.
- **Banking / Payment Actions:** SCAMNEX **cannot** freeze bank accounts, reverse UPI/card transfers, inspect private bank statements, or verify payment settlement from screenshots.
- **Commercial Use of Free Intel Keys:** Free VirusTotal Public API and Google Safe Browsing APIs are legally restricted to non-commercial evaluation.

---

## 10. Backend & Database Requirements

### Backend Requirements (FastAPI)
- **API Versioning & Docs:** `/api/v1/*` with OpenAPI 3 (`/docs`, `/redoc`), Pydantic v2 schema validation, CORS allow-listing, security response headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`).
- **Auth & RBAC:** `bcrypt` (cost 12) password hashing, HS256 JWT bearer tokens, role enforcement (`user`, `moderator`, `admin`) via `deps.py`.
- **Abuse & Safety Controls:** Per-bucket sliding-window rate limiter (`rate_limit.py`), upload byte ceiling (`MAX_UPLOAD_SIZE_MB=8`), Pillow image structure validation, strict SSRF DNS/IP validation, and sensitive-digit redaction in stored previews.

### Relational Database Requirements (PostgreSQL / Supabase)
- **18 Tables:** `users`, `user_profiles`, `scan_requests`, `scan_results`, `scan_evidence`, `threat_sources`, `scam_campaigns`, `threat_indicators`, `threat_reports`, `saved_investigations`, `notifications`, `education_modules`, `quiz_questions`, `quiz_attempts`, `user_learning_progress`, `admin_audit_logs`, `api_integration_logs`, `detection_rules`.
- **Integrity & Governance:** UUID primary keys, foreign-key cascades, composite query indexes, unique constraints (`email`, `(indicator_type, normalized_value)`, `(user_id, scan_request_id)`, `(user_id, module_id)`), Supabase Row Level Security (`002_rls_and_retention.sql`), and configurable TTL scan expiration (`purge_expired_scans()`).

---

## 11. Master Development Roadmap

| Phase | Scope | Status |
| :--- | :--- | :--- |
| **Phase 1–3: Core Platform & Multi-Modal MVP** | Branding (`SCAMNEX`), 35+ frontend routes (dark/light), FastAPI `/api/v1` backend, 18-table DB + RLS migrations, SSRF-safe URL analyzer, EN/TA/Tanglish/Hindi message analyzer, Email header analyzer, Image OCR + OpenCV QR/UPI scanner, 10-step explainable scoring engine, India 15-category & UPI assistant, Relationship Graph, Community reporting, Awareness Center quizzes, Emergency 1930 assistant, RBAC Admin Command Center, automated pytest suite & Next.js production build. | **Completed & Verified (`c:\bharani`)** |
| **Phase 4: Enhanced Sandbox & Forensic Depth** | `visibility: private` URLScan active scan polling (live safe screenshot + DOM snapshot rendering in UI), RDAP/WHOIS domain-age & TLS certificate transparency checker, conversational follow-up Q&A drawer on investigation reports, automated background TTL purge scheduler. | **Planned (`[Requires Additional Development]`)** |
| **Phase 5: Commercial Threat Intelligence Upgrade** | Replace non-commercial Safe Browsing / VT Public lookups with **Google Cloud Web Risk** (local `computeDiff` + `uris.search`), **VirusTotal Enterprise**, and optional **MDTI / Bitdefender TI** file-hash & host-pair adapters. | **Planned (`[Requires Commercial Licensing]`)** |
| **Phase 6: Omnichannel & Proactive Defense** | Manifest V3 Browser Extension (SmartScreen-style inline phishing warning + link hover check), WhatsApp / Telegram Official Bot webhooks (Scamio-style chat triage), Android/iOS Companion Share-Sheet app, and Deepfake Video/Voice-Note detector (Norton Genie-style audio/frame forensics). | **Planned (`[Requires Additional Development]`)** |
