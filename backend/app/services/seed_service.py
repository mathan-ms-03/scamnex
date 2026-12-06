from datetime import date, datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.core.security import hash_password, mask_identifier_for_public, sha256_text
from app.models.orm import (
    DetectionRule,
    EducationModule,
    Notification,
    QuizQuestion,
    ScamCampaign,
    ThreatIndicator,
    ThreatReport,
    ThreatSource,
    User,
    UserProfile,
)

DEFAULT_SAFETY_CHECKLIST = {
    "upi_pin_never_for_receive": False,
    "enabled_2fa_email_banking": False,
    "never_install_remote_apps": False,
    "verify_domains_before_login": False,
    "saved_1930_helpline": False,
    "family_scam_briefing_done": False,
}


def seed_database(db: Session) -> None:
    # 1. Seed Threat Sources
    sources_seed = [
        ("scamnex_rules", "SCAMNEX Deterministic Heuristic & Brand Engine", "rule_engine", None, "Rule-based phishing, typosquatting, punycode, UPI URI, and social engineering engine."),
        ("gemini_ai", "Google Gemini Explainable Analysis", "external_api", "https://ai.google.dev/", "Structured natural-language scam reasoning and multilingual guidance."),
        ("google_safebrowsing", "Google Safe Browsing / Web Risk", "external_api", "https://developers.google.com/safe-browsing", "URL threat lookup when configured and consented."),
        ("virustotal", "VirusTotal Multi-Engine Lookup", "external_api", "https://www.virustotal.com/", "Multi-vendor URL reputation lookup when configured and consented."),
        ("urlscan", "URLScan.io Public Telemetry", "external_api", "https://urlscan.io/", "Public URL scan lookup when configured and consented."),
        ("rbi_kehta_hai", "RBI Kehta Hai / Official Banking Advisories", "authoritative", "https://www.rbi.org.in/", "Reserve Bank of India consumer safety guidance."),
        ("cybercrime_1930", "National Cyber Crime Reporting Portal (1930)", "authoritative", "https://cybercrime.gov.in/", "India MHA cyber fraud helpline 1930 and reporting portal."),
        ("scamnex_demo_feed", "SCAMNEX Labeled Demonstration Patterns", "demonstration", None, "Clearly labeled demonstration patterns for testing and awareness."),
    ]
    source_map = {}
    for code, name, stype, url, desc in sources_seed:
        obj = db.query(ThreatSource).filter(ThreatSource.code == code).first()
        if not obj:
            obj = ThreatSource(code=code, name=name, source_type=stype, base_url=url, description=desc)
            db.add(obj)
            db.flush()
        source_map[code] = obj

    # 2. Seed Scam Campaigns & Indicators (labeled demonstration data)
    campaigns_seed = [
        {
            "slug": "demo-bank-kyc-suspension",
            "title": "Bank KYC Expiration & PAN Re-verification Lure (Demo)",
            "scam_category": "Fake KYC updates",
            "impersonated_brand": "Indian Retail Banking (Demo Pattern)",
            "description": "SMS/WhatsApp lure claiming bank KYC or PAN is suspended today unless verified via an unofficial shortened link.",
            "message_pattern": "Dear Customer, your bank account KYC is suspended today. Update PAN immediately at short-link.",
            "verification_status": "demonstration",
            "severity": "high",
            "is_demo_data": True,
            "indicators": [
                ("domain", "sbi-kyc-verify-demo.xyz", "sbi-kyc-verify-demo.xyz"),
                ("keyword_pattern", "kyc-suspended-24h-lure", "Template: Account KYC suspended within 24h"),
            ],
        },
        {
            "slug": "demo-upi-collect-refund",
            "title": "UPI Collect Request Disguised as Cashback / Refund (Demo)",
            "scam_category": "UPI payment scams",
            "impersonated_brand": "UPI Payment Apps (Demo Pattern)",
            "description": "Victim is asked to scan a QR or enter UPI PIN on a collect request to 'receive' cashback or marketplace refund.",
            "message_pattern": "Scan QR or approve collect request and enter UPI PIN to receive Rs. 4,500 cashback.",
            "verification_status": "demonstration",
            "severity": "critical",
            "is_demo_data": True,
            "indicators": [
                ("upi_handle", "cashback-claim-demo@okaxis", "cashback-claim-demo@okaxis (Demo)"),
                ("keyword_pattern", "pin-to-receive-money", "Template: Enter PIN / Scan QR to receive money"),
            ],
        },
        {
            "slug": "demo-courier-customs-fee",
            "title": "Courier Incomplete Address & Small Handling Fee Lure (Demo)",
            "scam_category": "Courier and delivery scams",
            "impersonated_brand": "India Post / Courier Services (Demo Pattern)",
            "description": "Fake parcel notice claiming incomplete address and charging a small Rs. 25 fee on a lookalike tracking domain.",
            "message_pattern": "IndiaPost parcel held at hub due to incomplete address. Update within 12 hours and pay Rs. 25.",
            "verification_status": "demonstration",
            "severity": "high",
            "is_demo_data": True,
            "indicators": [
                ("domain", "indiapost-track-demo.top", "indiapost-track-demo.top"),
                ("keyword_pattern", "courier-address-fee-lure", "Template: Parcel held + Rs.25 redelivery fee"),
            ],
        },
        {
            "slug": "demo-task-telegram-job",
            "title": "Prepaid Social-Task & Work-From-Home Lure (Demo)",
            "scam_category": "Fake work-from-home offers",
            "impersonated_brand": "E-Commerce & Media Platforms (Demo Pattern)",
            "description": "Unsolicited message promising Rs. 3,000-8,000/day for liking posts before escalating to prepaid VIP task deposits.",
            "message_pattern": "Earn Rs. 5,000 daily from home by rating merchant products. Contact Telegram receptionist.",
            "verification_status": "demonstration",
            "severity": "high",
            "is_demo_data": True,
            "indicators": [
                ("domain", "vip-task-rewards-demo.click", "vip-task-rewards-demo.click"),
                ("keyword_pattern", "prepaid-wfh-daily-income", "Template: Daily WFH payout + Telegram task"),
            ],
        },
    ]

    for c in campaigns_seed:
        camp = db.query(ScamCampaign).filter(ScamCampaign.slug == c["slug"]).first()
        if not camp:
            camp = ScamCampaign(
                slug=c["slug"],
                title=c["title"],
                scam_category=c["scam_category"],
                impersonated_brand=c["impersonated_brand"],
                description=c["description"],
                message_pattern=c["message_pattern"],
                verification_status=c["verification_status"],
                severity=c["severity"],
                is_demo_data=c["is_demo_data"],
            )
            db.add(camp)
            db.flush()
        for itype, norm_val, disp_val in c["indicators"]:
            exists = db.query(ThreatIndicator).filter(
                ThreatIndicator.indicator_type == itype,
                ThreatIndicator.normalized_value == norm_val,
            ).first()
            if not exists:
                db.add(
                    ThreatIndicator(
                        indicator_type=itype,
                        normalized_value=norm_val,
                        display_value=disp_val,
                        scam_category=c["scam_category"],
                        campaign_id=camp.id,
                        source_id=source_map["scamnex_demo_feed"].id,
                        verification_status="demonstration",
                        confidence="High",
                        notes="Labeled demonstration pattern representing documented Indian scam tactics.",
                        is_demo_data=True,
                    )
                )

    # 3. Seed Configurable Detection Rules
    rules_seed = [
        ("URL_TYPOSQUATTING", "Brand Typosquatting & Lookalike Guard", "url_structure", "high", 22, "Detects Levenshtein edit distance 1-2 or embedded brand tokens on non-official domains."),
        ("URL_PUNYCODE_HOMOGRAPH", "Punycode / Homograph Spoof Detector", "homograph", "high", 22, "Flags xn-- internationalized labels and mixed-script Unicode homoglyphs."),
        ("URL_SHORTENER", "Shortened URL Redirection Flag", "redirect_risk", "medium", 13, "Flags bit.ly, tinyurl.com, rb.gy and shortener links concealing true targets."),
        ("URL_DIRECT_APK_DOWNLOAD", "Direct Android APK Download Guard", "malware_risk", "critical", 34, "Flags direct .apk links frequently used in Indian KYC/e-Challan trojan lures."),
        ("MSG_OTP_PIN_HARVEST", "OTP / UPI PIN / CVV Solicitation Detector", "credential_harvesting", "critical", 34, "Detects English, Tamil, Tanglish, and Hindi requests asking users to share OTPs or PINs."),
        ("MSG_UPI_RECEIVE_PIN_TRAP", "UPI PIN-to-Receive Contradiction Detector", "upi_deception", "critical", 34, "Catches lures telling users to scan QR or enter PIN to receive money or refunds."),
        ("MSG_BANK_KYC_SUSPENSION", "Urgent Bank KYC / PAN Block Lure", "impersonation_urgency", "high", 22, "Detects 24-hour account block threats combined with KYC/PAN/SIM verification terms."),
        ("MSG_EXTORTION_DIGITAL_ARREST", "Digital Arrest / Police / Customs Intimidation", "intimidation", "critical", 34, "Detects fake CBI/ED/Customs/TRAI extortion claims."),
        ("MSG_REMOTE_ACCESS_APP", "Remote Screen-Share App Request Guard", "remote_access", "critical", 34, "Flags AnyDesk, TeamViewer, QuickSupport, and RustDesk instructions."),
        ("EMAIL_REPLY_TO_MISMATCH", "Email From vs Reply-To / Webmail Spoof Check", "email_spoofing", "high", 22, "Flags header mismatches and corporate brand impersonation via free webmail."),
    ]
    for code, name, cat, sev, weight, desc in rules_seed:
        if not db.query(DetectionRule).filter(DetectionRule.code == code).first():
            db.add(DetectionRule(code=code, name=name, category=cat, severity=sev, weight=weight, pattern_summary=desc, is_enabled=True))

    # 4. Seed Education Modules & Bilingual Quizzes (EN + TA)
    modules_seed = [
        {
            "slug": "upi-and-qr-safety-essentials",
            "category": "UPI Safety",
            "difficulty": "beginner",
            "title_en": "UPI & QR Code Safety Essentials (RBI Grounded)",
            "title_ta": "UPI மற்றும் QR குறியீடு பாதுகாப்பு அடிப்படைகள்",
            "summary_en": "Learn why entering a UPI PIN or scanning a QR code can only send money, and how to spot collect-request traps.",
            "summary_ta": "UPI PIN அல்லது QR ஸ்கேன் பணம் அனுப்ப மட்டுமே பயன்படும் என்பதையும், Collect கோரிக்கை மோசடிகளை அடையாளம் காண்பதையும் கற்றுக்கொள்ளுங்கள்.",
            "estimated_minutes": 5,
            "order_index": 1,
            "content_en": {
                "sections": [
                    {"heading": "The Golden Rule of UPI", "body": "To receive money into your bank account via UPI, you NEVER need to enter your UPI PIN, tap Approve on a Pay prompt, or scan a QR code."},
                    {"heading": "How Collect-Request Scams Work", "body": "Fraudsters pose as online buyers or customer support agents and trigger a 'Collect Request' on your app, claiming it is a refund. Entering your PIN debits your own account."},
                    {"heading": "Verify Before Authorizing", "body": "Always inspect the registered Payee Name (`pn`) and exact Rupee amount shown inside your UPI app before entering a PIN."}
                ],
                "labeled_example": "Labeled Demo Scam Example: 'Buyer sent Rs. 5,000. Scan this QR and enter UPI PIN to credit amount.' -> High Risk: Scanning initiates outgoing payment."
            },
            "content_ta": {
                "sections": [
                    {"heading": "UPI பாதுகாப்பு அடிப்படை விதி", "body": "உங்கள் வங்கிக் கணக்கிற்குப் பணம் வர, நீங்கள் ஒருபோதும் UPI PIN-ஐ உள்ளிடவோ அல்லது QR குறியீட்டை ஸ்கேன் செய்யவோ தேவையில்லை."},
                    {"heading": "Collect கோரிக்கை மோசடி", "body": "மோசடியாளர்கள் பணத்தைத் திருப்பி அனுப்புவதாகக் கூறி 'Pay / Approve' கோரிக்கை அனுப்புவார்கள். நீங்கள் PIN உள்ளிட்டால் உங்கள் கணக்கிலிருந்து பணம் கழிக்கப்படும்."},
                    {"heading": "சரிபார்த்துச் செயல்படுங்கள்", "body": "பணம் அனுப்பும் முன் செயலியில் காட்டப்படும் பெறுநரின் பெயர் மற்றும் தொகையை எப்போதும் உறுதிப்படுத்தவும்."}
                ],
                "labeled_example": "மாதிரி மோசடி உதாரணம்: 'ரூ.5,000 பெற இந்த QR-ஐ ஸ்கேன் செய்து PIN உள்ளிடவும்' -> ஆபத்து: இது பணம் வெளியே அனுப்பும் கோரிக்கை."
            },
            "questions": [
                {
                    "q_en": "An online buyer says they sent you money and asks you to scan a QR code and enter your UPI PIN to receive it. What should you do?",
                    "q_ta": "ஒருவர் உங்களுக்குப் பணம் அனுப்பியதாகக் கூறி QR குறியீட்டை ஸ்கேன் செய்து UPI PIN உள்ளிடச் சொன்னால் என்ன செய்ய வேண்டும்?",
                    "opts_en": [
                        "Scan the QR code and enter PIN quickly",
                        "Refuse immediately — scanning a QR and entering UPI PIN only sends money out",
                        "Enter an incorrect PIN twice first",
                        "Share a screenshot of your PIN"
                    ],
                    "opts_ta": [
                        "உடனே ஸ்கேன் செய்து PIN உள்ளிட வேண்டும்",
                        "மறுக்க வேண்டும் — QR ஸ்கேன் மற்றும் PIN பணம் அனுப்ப மட்டுமே பயன்படும்",
                        "தவறான PIN-ஐ இரண்டு முறை உள்ளிட வேண்டும்",
                        "PIN ஸ்கிரீன்ஷாட்டைப் பகிர வேண்டும்"
                    ],
                    "correct": 1,
                    "exp_en": "Per RBI consumer awareness guidance, receiving money via UPI never requires scanning a QR code or entering your PIN.",
                    "exp_ta": "RBI வழிகாட்டுதலின்படி, பணம் பெறுவதற்கு QR ஸ்கேன் செய்யவோ UPI PIN உள்ளிடவோ தேவையில்லை."
                },
                {
                    "q_en": "Which element inside your UPI confirmation screen confirms who will actually receive your payment?",
                    "q_ta": "உங்கள் பணம் உண்மையில் யாருக்குச் செல்கிறது என்பதை UPI திரையில் எது உறுதிப்படுத்துகிறது?",
                    "opts_en": [
                        "The WhatsApp profile picture of the caller",
                        "The registered banking Payee Name and VPA displayed inside the official UPI app",
                        "A screenshot sent by the seller",
                        "The SMS sender code"
                    ],
                    "opts_ta": [
                        "அழைப்பவரின் WhatsApp புகைப்படம்",
                        "அதிகாரப்பூர்வ UPI செயலியில் காட்டப்படும் பதிவு செய்யப்பட்ட வங்கிப் பெயர் மற்றும் VPA",
                        "விற்பனையாளர் அனுப்பிய ஸ்கிரீன்ஷாட்",
                        "SMS குறியீடு"
                    ],
                    "correct": 1,
                    "exp_en": "Always verify the registered payee name shown directly by your UPI app before authorizing.",
                    "exp_ta": "பணம் செலுத்தும் முன் அதிகாரப்பூர்வ UPI செயலியில் காட்டப்படும் பெறுநரின் வங்கிப் பெயரைச் சரிபார்க்கவும்."
                }
            ]
        },
        {
            "slug": "spotting-phishing-and-lookalike-domains",
            "category": "Phishing Awareness",
            "difficulty": "beginner",
            "title_en": "Spotting Phishing Links & Lookalike Domains",
            "title_ta": "ஃபிஷிங் இணைப்புகள் மற்றும் போலி இணையதளங்களைக் கண்டறிதல்",
            "summary_en": "Understand typosquatting, shortened URLs, subdomain tricks, and punycode spoofing.",
            "summary_ta": "போலி டொமைன் பெயர்கள், சுருக்கப்பட்ட இணைப்புகள் மற்றும் துணை-டொமைன் தந்திரங்களை அறிந்து கொள்ளுங்கள்.",
            "estimated_minutes": 6,
            "order_index": 2,
            "content_en": {
                "sections": [
                    {"heading": "Read the Root Domain Right-to-Left", "body": "In `sbi-kyc.login-update.xyz`, the real owner is `login-update.xyz`, NOT `sbi`! Attackers put trusted brand names on the left side as subdomains."},
                    {"heading": "Beware Shortened Links in Urgent SMS", "body": "Real banks and government agencies rarely rely on random shortened links (`bit.ly`, `rb.gy`) paired with 2-hour account block threats."}
                ],
                "labeled_example": "Labeled Demo URL Example: `https://indiapost-parcel-help.top/kyc` -> High Risk: Disguised TLD `.top` and unofficial domain."
            },
            "content_ta": {
                "sections": [
                    {"heading": "உண்மையான டொமைனை வலமிருந்து இடமாகப் படியுங்கள்", "body": "`sbi-kyc.login-update.xyz` என்பதில் உண்மையான தளம் `login-update.xyz` மட்டுமே; `sbi` அல்ல."},
                    {"heading": "சுருக்கப்பட்ட இணைப்புகளில் கவனம்", "body": "அவசர எச்சரிக்கைகளுடன் வரும் `bit.ly` போன்ற இணைப்புகளை நேரடியாகக் கிளிக் செய்யாதீர்கள்."}
                ],
                "labeled_example": "மாதிரி போலி இணைப்பு: `https://indiapost-parcel-help.top/kyc` -> அதிகாரப்பூர்வ `.gov.in` தளம் அல்ல."
            },
            "questions": [
                {
                    "q_en": "In the URL `https://hdfc-verify.account-help.xyz/login`, which domain actually controls the website?",
                    "q_ta": "`https://hdfc-verify.account-help.xyz/login` என்ற முகவரியில் இணையதளத்தை உண்மையில் கட்டுப்படுத்தும் டொமைன் எது?",
                    "opts_en": ["hdfc-verify", "account-help.xyz", "login", "hdfcbank.com"],
                    "opts_ta": ["hdfc-verify", "account-help.xyz", "login", "hdfcbank.com"],
                    "correct": 1,
                    "exp_en": "The registered root domain right before the first `/` is `account-help.xyz`; `hdfc-verify` is just a deceptive subdomain.",
                    "exp_ta": "முதல் `/` குறியீட்டிற்கு முன் உள்ள `account-help.xyz` என்பதே உண்மையான டொமைன்; `hdfc-verify` என்பது ஏமாற்றும் துணை-டொமைன்."
                }
            ]
        },
        {
            "slug": "password-and-mfa-hardening",
            "category": "Password Safety",
            "difficulty": "intermediate",
            "title_en": "Password Hygiene & Multi-Factor Protection",
            "title_ta": "கடவுச்சொல் மற்றும் இரு-காரணி பாதுகாப்பு (MFA)",
            "summary_en": "Why password reuse leads to account takeover and how authenticator apps stop phishing.",
            "summary_ta": "ஒரே கடவுச்சொல்லைப் பயன்படுத்துவதால் ஏற்படும் ஆபத்தும், MFA பாதுகாப்பின் முக்கியத்துவமும்.",
            "estimated_minutes": 5,
            "order_index": 3,
            "content_en": {
                "sections": [
                    {"heading": "Never Reuse Passwords Across Banking & Email", "body": "If a shopping forum leaks your password, attackers automatically test that email/password pair on banking, Gmail, and social accounts."},
                    {"heading": "Use Password Managers as Anti-Phishing Shields", "body": "A password manager checks the exact domain before autofilling; if it refuses to autofill on a lookalike site, treat that as a warning sign."}
                ],
                "labeled_example": "Labeled Demo Security Tip: Enable app-based TOTP MFA and WhatsApp Two-Step PIN so SIM swaps or forwarded codes cannot hijack accounts."
            },
            "content_ta": {
                "sections": [
                    {"heading": "ஒரே கடவுச்சொல்லைத் தவிர்க்கவும்", "body": "ஒரு தளத்தில் கடவுச்சொல் கசிந்தால், அதே கடவுச்சொல்லைப் பயன்படுத்தி உங்கள் மின்னஞ்சல் மற்றும் வங்கிக் கணக்குகளையும் ஹேக்கர்கள் அணுகலாம்."},
                    {"heading": "கடவுச்சொல் மேலாளர் (Password Manager)", "body": "போலி இணையதளங்களில் கடவுச்சொல் மேலாளர்கள் தானாக நிரப்பாது; இது போலி தளத்தைக் கண்டறிய உதவும்."}
                ],
                "labeled_example": "பாதுகாப்பு குறிப்பு: WhatsApp மற்றும் மின்னஞ்சலுக்கு Two-Step Verification PIN அமைக்கவும்."
            },
            "questions": [
                {
                    "q_en": "Why does a password manager help protect against lookalike phishing websites?",
                    "q_ta": "போலி ஃபிஷிங் தளங்களிலிருந்து பாதுகாக்க கடவுச்சொல் மேலாளர் எவ்வாறு உதவுகிறது?",
                    "opts_en": [
                        "It shares your password with friends",
                        "It only autofills credentials when the exact legitimate domain matches",
                        "It disables HTTPS",
                        "It lets you use '123456' everywhere"
                    ],
                    "opts_ta": [
                        "கடவுச்சொல்லை நண்பர்களுடன் பகிரும்",
                        "சரியான அதிகாரப்பூர்வ டொமைன் பொருந்தினால் மட்டுமே தானாக நிரப்பும்",
                        "HTTPS-ஐ நிறுத்தும்",
                        "எல்லா இடங்களிலும் '123456' பயன்படுத்த அனுமதிக்கும்"
                    ],
                    "correct": 1,
                    "exp_en": "Password managers match exact domain origins and won't autofill on typosquatted domains.",
                    "exp_ta": "சரியான டொமைன் இருந்தால் மட்டுமே கடவுச்சொல் மேலாளர் தானாக நிரப்பும்."
                }
            ]
        },
        {
            "slug": "social-engineering-and-digital-arrest-defense",
            "category": "Social Engineering",
            "difficulty": "intermediate",
            "title_en": "Defending Against Social Engineering & 'Digital Arrest'",
            "title_ta": "சமூகப் பொறியியல் மற்றும் 'டிஜிட்டல் கைது' மோசடி பாதுகாப்பு",
            "summary_en": "Recognize fear tactics, fake police/customs/TRAI calls, and WhatsApp impersonation.",
            "summary_ta": "போலி காவல்துறை, சுங்கத்துறை மற்றும் அவசரப் பயமுறுத்தல் அழைப்புகளை எவ்வாறு எதிர்கொள்வது.",
            "estimated_minutes": 6,
            "order_index": 4,
            "content_en": {
                "sections": [
                    {"heading": "No Such Thing as 'Digital Arrest'", "body": "Police, CBI, Enforcement Directorate, and Customs NEVER keep citizens under video-call arrest or demand transfers to 'safe custody accounts'."},
                    {"heading": "Break the Artificial Isolation", "body": "Scammers instruct targets not to tell family or hang up. Always disconnect, call a trusted family member, and verify via official helplines."}
                ],
                "labeled_example": "Labeled Demo Scenario: Caller claims a parcel with your Aadhaar contained illegal items and demands a Skype video appearance."
            },
            "content_ta": {
                "sections": [
                    {"heading": "'டிஜிட்டல் கைது' என்பது கிடையாது", "body": "காவல்துறை, CBI அல்லது சுங்கத்துறை ஒருபோதும் வீடியோ அழைப்பு மூலம் கைது செய்வதில்லை அல்லது பணம் அனுப்பச் சொல்வதில்லை."},
                    {"heading": "அவசர அழுத்தத்தைத் தவிர்க்கவும்", "body": "யாருக்கும் சொல்லாதீர்கள் என அழைப்பாளர் மிரட்டினால், உடனே அழைப்பைத் துண்டித்து குடும்பத்தினருடன் பேசுங்கள்."}
                ],
                "labeled_example": "மாதிரி மோசடி: உங்கள் ஆதார் பெயரில் சட்டவிரோத பார்சல் வந்துள்ளது என மிரட்டிப் பணம் கேட்பது."
            },
            "questions": [
                {
                    "q_en": "A caller in police uniform on WhatsApp video says you are under 'digital arrest' and must transfer money to prove innocence. What is true?",
                    "q_ta": "WhatsApp வீடியோ அழைப்பில் போலீஸ் உடையில் ஒருவர் 'டிஜிட்டல் கைது' எனக் கூறி பணம் கேட்டால் உண்மை என்ன?",
                    "opts_en": [
                        "It is a standard court procedure",
                        "It is a scam — Indian law enforcement never conducts digital arrests or demands bail transfers over video calls",
                        "You must stay on the call for 24 hours",
                        "You should share your bank balance first"
                    ],
                    "opts_ta": [
                        "அது சாதாரண நீதிமன்ற நடைமுறை",
                        "அது மோசடி — இந்திய காவல்துறை வீடியோ அழைப்பில் கைது செய்வதில்லை",
                        "24 மணி நேரம் அழைப்பில் இருக்க வேண்டும்",
                        "முதலில் வங்கி இருப்பைப் பகிர வேண்டும்"
                    ],
                    "correct": 1,
                    "exp_en": "Disconnect immediately and report the caller at cybercrime.gov.in or 1930.",
                    "exp_ta": "உடனே அழைப்பைத் துண்டித்து 1930 அல்லது cybercrime.gov.in-ல் புகார் செய்யவும்."
                }
            ]
        },
        {
            "slug": "family-and-senior-digital-safety",
            "category": "Family Digital Safety",
            "difficulty": "advanced",
            "title_en": "Family & Senior Citizen Digital Protection Plan",
            "title_ta": "குடும்பம் மற்றும் மூத்த குடிமக்களுக்கான டிஜிட்டல் பாதுகாப்புத் திட்டம்",
            "summary_en": "Practical household safeguards: remote-app blocks, safe verification codewords, and 1930 rapid-response readiness.",
            "summary_ta": "குடும்ப உறுப்பினர்களைப் பாதுகாக்க தொலைதூர செயலிகளைத் தடுத்தல் மற்றும் 1930 அவசர உதவித் தயார்நிலை.",
            "estimated_minutes": 7,
            "order_index": 5,
            "content_en": {
                "sections": [
                    {"heading": "Prevent Remote-Access & APK Sideloading", "body": "Disable 'Install unknown apps' on family phones and educate elders never to install AnyDesk or TeamViewer on instructions from callers."},
                    {"heading": "Establish a Two-Minute Verification Pact", "body": "Agree within your family to verify any urgent hospital/emergency transfer request by calling the person back on their existing saved phone number."}
                ],
                "labeled_example": "Family Safety Habit: Pin Cybercrime Helpline 1930 and your bank's official fraud desk number on the home refrigerator or contacts."
            },
            "content_ta": {
                "sections": [
                    {"heading": "தெரியாத APK மற்றும் Screen-Sharing செயலிகளைத் தடுக்கவும்", "body": "அழைப்பவர்களின் பேச்சைக் கேட்டு AnyDesk/TeamViewer நிறுவ வேண்டாம் எனப் பெரியவர்களுக்குக் கற்பிக்கவும்."},
                    {"heading": "இரண்டு நிமிட சரிபார்ப்பு விதி", "body": "அவசரப் பண உதவி கேட்டு வரும் எந்தச் செய்தியையும், சேமித்த பழைய எண்ணில் அழைத்து உறுதிப்படுத்திய பின்னரே உதவவும்."}
                ],
                "labeled_example": "குடும்பப் பாதுகாப்பு பழக்கம்: 1930 சைபர் கிரைம் உதவி எண்ணை அனைவரின் தொலைபேசியிலும் சேமித்து வைக்கவும்."
            },
            "questions": [
                {
                    "q_en": "Why should seniors never install AnyDesk or QuickSupport during a customer-care call?",
                    "q_ta": "வாடிக்கையாளர் சேவை அழைப்பின் போது மூத்த குடிமக்கள் ஏன் AnyDesk அல்லது QuickSupport நிறுவக் கூடாது?",
                    "opts_en": [
                        "It slows down ringtones",
                        "It lets the scammer see their screen, intercept OTPs, and control banking apps remotely",
                        "It deletes WhatsApp stickers",
                        "It blocks Wi-Fi permanently"
                    ],
                    "opts_ta": [
                        "ரிங்டோன் சத்தம் குறையும்",
                        "மோசடியாளர் திரையைப் பார்த்து OTP மற்றும் வங்கிச் செயலிகளைக் கட்டுப்படுத்த முடியும்",
                        "WhatsApp ஸ்டிக்கர்கள் அழியும்",
                        "Wi-Fi நிரந்தரமாகத் துண்டிக்கப்படும்"
                    ],
                    "correct": 1,
                    "exp_en": "Remote screen-sharing hands visual and touch control of the phone directly to the attacker.",
                    "exp_ta": "திரை பகிர்வு செயலிகள் உங்கள் தொலைபேசியின் கட்டுப்பாட்டை மோசடியாளரிடம் ஒப்படைத்துவிடும்."
                }
            ]
        }
    ]

    for m in modules_seed:
        mod = db.query(EducationModule).filter(EducationModule.slug == m["slug"]).first()
        if not mod:
            mod = EducationModule(
                slug=m["slug"],
                category=m["category"],
                difficulty=m["difficulty"],
                title_en=m["title_en"],
                title_ta=m["title_ta"],
                summary_en=m["summary_en"],
                summary_ta=m["summary_ta"],
                content_en=m["content_en"],
                content_ta=m["content_ta"],
                estimated_minutes=m["estimated_minutes"],
                order_index=m["order_index"],
            )
            db.add(mod)
            db.flush()
            for q in m["questions"]:
                db.add(
                    QuizQuestion(
                        module_id=mod.id,
                        question_en=q["q_en"],
                        question_ta=q["q_ta"],
                        options_en=q["opts_en"],
                        options_ta=q["opts_ta"],
                        correct_option_index=q["correct"],
                        explanation_en=q["exp_en"],
                        explanation_ta=q["exp_ta"],
                    )
                )

    # 5. Seed Default Accounts (User, Moderator, Admin) for immediate demo & evaluation
    demo_accounts = [
        ("analyst@scamnex.dev", "ScamnexUser#2026", "Ananya Raman", "user"),
        ("moderator@scamnex.dev", "ScamnexMod#2026", "Karthik Subramanian", "moderator"),
        ("admin@scamnex.dev", "ScamnexAdmin#2026", "Arjun Natarajan", "admin"),
    ]
    user_map = {}
    for email, raw_pw, full_name, role in demo_accounts:
        usr = db.query(User).filter(User.email == email).first()
        if not usr:
            usr = User(
                email=email,
                password_hash=hash_password(raw_pw),
                full_name=full_name,
                role=role,
                is_active=True,
                is_verified=True,
            )
            db.add(usr)
            db.flush()
            db.add(
                UserProfile(
                    user_id=usr.id,
                    preferred_language="en",
                    theme_preference="dark",
                    allow_external_lookup=False,
                    store_scan_content=True,
                    retention_days=30,
                    safety_checklist=dict(DEFAULT_SAFETY_CHECKLIST),
                    awareness_score=20 if role == "user" else 65,
                )
            )
            db.add(
                Notification(
                    user_id=usr.id,
                    title="Welcome to SCAMNEX Command Center",
                    message="Review your privacy settings and explore the Universal Scam Scanner and RBI-grounded UPI Safety Assistant.",
                    notification_type="security",
                    link_url="/scanner",
                )
            )
        user_map[role] = usr

    # 6. Seed Sample Community Reports (showing clear verification tiers)
    if db.query(ThreatReport).count() == 0:
        sample_reports = [
            (
                "Fake KYC updates",
                "domain",
                "sbi-kyc-verify-demo.xyz",
                "Received SMS claiming account KYC expired with link to sbi-kyc-verify-demo.xyz (Sample/Demo report).",
                "independently_verified",
                "Verified by moderator pattern review; flagged as demonstration indicator.",
            ),
            (
                "Courier and delivery scams",
                "url",
                "https://indiapost-track-demo.top/update",
                "SMS demanding Rs. 25 address redelivery charge before parcel release (Sample/Demo report).",
                "under_review",
                "Queued for moderator review against courier campaign patterns.",
            ),
            (
                "UPI payment scams",
                "upi_handle",
                "refund-helpdesk-demo@okicici",
                "Caller asked to approve collect request to receive Rs. 1,500 marketplace refund (Sample/Demo report).",
                "user_reported",
                None,
            ),
        ]
        for cat, itype, ident, desc, vstatus, mnotes in sample_reports:
            db.add(
                ThreatReport(
                    reporter_user_id=user_map["user"].id,
                    threat_category=cat,
                    indicator_type=itype,
                    submitted_identifier=ident,
                    masked_identifier=mask_identifier_for_public(ident, itype),
                    identifier_hash=sha256_text(ident.lower()),
                    description=desc,
                    observed_date=date.today() - timedelta(days=2),
                    verification_status=vstatus,
                    moderator_id=user_map["moderator"].id if mnotes else None,
                    moderator_notes=mnotes,
                    reviewed_at=datetime.now(timezone.utc) if mnotes else None,
                )
            )

    db.commit()
