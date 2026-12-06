# SCAMNEX — AI Scam Intelligence, Detection & Digital Protection Platform

**Tagline:** *Detect. Understand. Stay Protected.*

SCAMNEX is a full-stack, explainable AI cybersecurity platform designed to help everyday citizens identify, analyze, understand, and prevent digital scams across URLs, SMS/WhatsApp/Telegram messages, emails, screenshots, and QR/UPI codes—with dedicated coverage for Indian digital scam vectors and bilingual (English & Tamil / Tanglish / Hindi) protection.

---

## Architecture Overview

```
c:\bharani\
├── backend/                  # FastAPI REST API + AI, Rule, OCR, QR & Threat Intel Services
│   ├── app/
│   │   ├── api/v1/           # Auth, Scans, Dashboard, Intelligence, Education, Profile, Admin
│   │   ├── core/             # Config, Database (SQLAlchemy), JWT/bcrypt Security, SSRF Guard, Rate Limiter
│   │   ├── models/           # All 17 core relational tables + detection rules
│   │   ├── schemas/          # Pydantic v2 validation schemas
│   │   └── services/         # URL, Message, Email, Image/OCR/QR, Threat Intel, Gemini AI, Scoring & Graph
│   ├── tests/                # Automated pytest security & functional verification suite
│   └── requirements.txt
├── frontend/                 # Next.js App Router + TypeScript + Tailwind + Framer Motion + Recharts
│   └── src/                  # Public pages, Command Center, Multi-Modal Scanners, Admin Center
├── database/migrations/      # PostgreSQL / Supabase DDL, Row Level Security (RLS), Retention & Seeds
├── docs/                     # API & Deployment Reference
├── .env.example              # Server & client environment template (zero secrets committed)
└── README.md
```

---

## Core Capabilities

1. **10-Step Universal Scam Scanner**: Auto-detects URLs, SMS/chat messages, email content, screenshots (JPG/PNG/WEBP), and QR/UPI payloads.
2. **Independent Rule-Based Security Engines (Never LLM-Alone)**:
   - **URL Analyzer**: SSRF guard (blocks localhost, RFC1918 private IPs, cloud metadata `169.254.169.254`), punycode (`xn--`), homograph characters, URL shorteners, suspicious TLDs, deep subdomains, Levenshtein typosquatting against Indian/global brands, direct `.apk` download alerts, and isolated redirect inspection.
   - **Multilingual Message Analyzer**: Detects OTP/PIN harvesting, UPI PIN-to-receive traps, bank KYC suspension threats, fake CBI/Customs "digital arrest" extortion, remote-access apps (AnyDesk/TeamViewer), prepaid WFH task scams, courier fees, and lottery lures in English, Tamil (`தமிழ்`), Tanglish, and Hindi.
   - **Email Security Analyzer**: Detects display-name spoofing, Reply-To mismatch, free webmail brand impersonation, high-risk attachments, and parses SPF/DKIM/DMARC **only when raw headers are supplied**.
   - **Image OCR & QR/UPI Inspector**: Validates magic bytes & upload size, decodes QR codes via OpenCV, parses `upi://pay` parameters (`pa`, `pn`, `am`, `cu`) with RBI safety rules, runs offline OCR via RapidOCR, and transparently explains screenshot verification limits.
3. **Consent-Gated External Threat Intelligence**: Integrates Google Safe Browsing, VirusTotal v3, and URLScan.io strictly on server-side env keys when enabled and user-consented; gracefully enters fallback/unavailable status otherwise without fabricating hits.
4. **Gemini Explainable AI**: Produces structured JSON explanations, multilingual localization, and attack storyboards when `GEMINI_API_KEY` is configured, backed by a deterministic explainability engine when offline.
5. **India Digital Scam Intelligence & UPI Safety Assistant**: 15 documented scam playbooks + RBI-grounded UPI assistant + Immediate Response Assistant highlighting Helpline **1930** and **https://cybercrime.gov.in/**.
6. **Scam Relationship Intelligence & Moderated Community Reporting**: Interactive SVG relationship graph + anonymized reporting (masks private phone numbers/emails, protects reporter identity, tracks duplicate counts, distinguishes `user_reported` / `under_review` / `independently_verified` / `confirmed_authoritative`).
7. **Security Awareness Center & RBAC Admin Command Center**: Bilingual EN/TA modules + quizzes + Digital Safety Awareness Score + Role-based User/Moderator/Admin panels + immutable audit logs.

---

## Local Development Setup

### Prerequisites
- Node.js 20+ (`npm`)
- Python 3.11+ (`venv` + `pip`)

### 1. Backend Setup
```powershell
cd c:\bharani\backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Copy environment variables (edit optional API keys in ..\.env)
Copy-Item ..\.env.example .\.env

# Start FastAPI server (auto-initializes SQLite DB & seeds demo/education data on startup)
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API docs available at: `http://127.0.0.1:8000/docs` and `http://127.0.0.1:8000/redoc`.

### 2. Frontend Setup
```powershell
cd c:\bharani\frontend
npm install
npm run dev
```
Open `http://localhost:3000`.

### 3. Demo Accounts (Evaluation / Hackathon)
- **Citizen User**: `analyst@scamnex.dev` / `ScamnexUser#2026`
- **Moderator**: `moderator@scamnex.dev` / `ScamnexMod#2026`
- **Administrator**: `admin@scamnex.dev` / `ScamnexAdmin#2026`

---

## Running Automated Tests
```powershell
cd c:\bharani
.\backend\.venv\Scripts\python.exe -m pytest backend\tests\test_scamnex_suite.py -v
```

Frontend verification:
```powershell
cd c:\bharani\frontend
npm run typecheck
npm run build
```

---

## Production Deployment (GitHub Pages Frontend + Hosted FastAPI Backend)

### 1. Frontend on GitHub Pages
GitHub Pages hosts static frontend assets (`frontend/out/`) automatically via [deploy-pages.yml](.github/workflows/deploy-pages.yml):
1. In your GitHub repository, open **Settings → Pages** and set **Source** to **GitHub Actions**.
2. Deploy the FastAPI backend (see Step 2) and add its HTTPS URL in **Settings → Secrets and variables → Actions → Variables** as `NEXT_PUBLIC_API_URL` (e.g. `https://scamnex-api.onrender.com`).
3. Every push to `main` builds `frontend/` with `GITHUB_PAGES=true` (`output: "export"`, `basePath: "/scamnex"`) and publishes to `https://mathan-ms-03.github.io/scamnex/`.

### 2. Backend (`FastAPI` + `PostgreSQL / Supabase`)
GitHub Pages only serves static HTML/JS/CSS and cannot execute Python servers or store server-side secrets. Deploy `backend/` using [backend/Dockerfile](backend/Dockerfile) or [render.yaml](render.yaml):
1. Apply database migrations in `database/migrations/` (`001_initial_schema.sql`, `002_rls_and_retention.sql`, `003_seed_education_and_demo.sql`) to your PostgreSQL or Supabase project.
2. Set `DATABASE_URL=postgresql+psycopg://...`, `CORS_ORIGINS=https://mathan-ms-03.github.io,http://localhost:3000`, and a strong `JWT_SECRET_KEY` in server environment variables.
3. Configure optional server-side keys (`GEMINI_API_KEY`, `GOOGLE_SAFE_BROWSING_API_KEY`, `VIRUSTOTAL_API_KEY`, `URLSCAN_API_KEY`). Never prefix secret keys with `NEXT_PUBLIC_`.
