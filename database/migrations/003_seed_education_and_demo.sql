-- ============================================================================
-- SCAMNEX Migration 003: Authoritative Threat Sources & Education Baseline Seed
-- Note: Clearly distinguishes authoritative sources vs demonstration entries.
-- ============================================================================

INSERT INTO threat_sources (code, name, source_type, base_url, description)
VALUES
    ('scamnex_rules', 'SCAMNEX Deterministic Heuristic & Brand Engine', 'rule_engine', NULL, 'Independent rule-based phishing, typosquatting, punycode, UPI URI, and social engineering indicator engine.'),
    ('gemini_ai', 'Google Gemini Explainable Analysis', 'external_api', 'https://ai.google.dev/', 'Structured natural-language scam reasoning, multilingual translation, and OCR/vision context engine.'),
    ('google_safebrowsing', 'Google Safe Browsing / Web Risk', 'external_api', 'https://developers.google.com/safe-browsing', 'Google threat intelligence URL reputation lookup when configured and user-consented.'),
    ('virustotal', 'VirusTotal Multi-Engine Lookup', 'external_api', 'https://www.virustotal.com/', 'Multi-vendor URL/domain reputation intelligence when configured and user-consented.'),
    ('urlscan', 'URLScan.io Public Telemetry', 'external_api', 'https://urlscan.io/', 'Sandbox URL behavior and screenshot telemetry when configured and user-consented.'),
    ('rbi_kehta_hai', 'RBI Kehta Hai / Official Banking Advisories', 'authoritative', 'https://www.rbi.org.in/', 'Official Reserve Bank of India consumer safety guidance on UPI, OTP, KYC, and QR fraud.'),
    ('cybercrime_1930', 'National Cyber Crime Reporting Portal (1930)', 'authoritative', 'https://cybercrime.gov.in/', 'Ministry of Home Affairs India official cyber fraud helpline 1930 and portal.'),
    ('scamnex_demo_feed', 'SCAMNEX Labeled Demonstration Feed', 'demonstration', NULL, 'Clearly labeled demonstration patterns representing realistic Indian & global scam vectors for offline evaluation.')
ON CONFLICT (code) DO NOTHING;

INSERT INTO scam_campaigns (slug, title, scam_category, impersonated_brand, region_focus, description, message_pattern, verification_status, severity, is_demo_data)
VALUES
    (
        'demo-bank-kyc-suspension',
        'Bank KYC Expiration & PAN Re-verification Lure (Demo)',
        'Fake KYC updates',
        'Major Indian Retail Banks',
        'India',
        'Demonstration pattern illustrating SMS/WhatsApp lures claiming a bank account or YONO/netbanking profile will be blocked within 24 hours unless KYC/PAN is updated via an unofficial short link.',
        'Dear Customer, your bank account KYC is suspended today. Update PAN immediately at [short-link] to avoid freeze.',
        'demonstration',
        'high',
        TRUE
    ),
    (
        'demo-upi-collect-refund',
        'UPI Collect Request Disguised as Cashback / Refund (Demo)',
        'UPI payment scams',
        'UPI Payment Apps',
        'India',
        'Demonstration pattern showing scammers sending a UPI Collect Request or QR code while instructing victims to enter their UPI PIN to receive money or a marketplace refund.',
        'Congratulations! Scan this QR or approve the UPI request and enter your PIN to receive Rs. 4,500 cashback.',
        'demonstration',
        'critical',
        TRUE
    ),
    (
        'demo-courier-customs-fee',
        'Unpaid Courier / India Post Address Redelivery Fee (Demo)',
        'Courier and delivery scams',
        'India Post / Private Couriers',
        'India',
        'Demonstration pattern of SMS messages alleging an incomplete address or small customs charge requiring card/UPI verification on a lookalike domain.',
        'Your parcel could not be delivered due to incomplete address. Update details within 12 hours and pay Rs. 25 handling fee.',
        'demonstration',
        'high',
        TRUE
    ),
    (
        'demo-task-telegram-job',
        'Prepaid Task & Part-Time Work-From-Home Lure (Demo)',
        'Fake work-from-home offers',
        'E-Commerce & Video Platforms',
        'India',
        'Demonstration pattern of WhatsApp/Telegram messages promising high daily payouts for liking posts or rating products, later demanding escalating prepaid deposits.',
        'Earn Rs. 3,000-8,000 daily from home by completing simple merchant review tasks. Message our Telegram receptionist.',
        'demonstration',
        'high',
        TRUE
    )
ON CONFLICT (slug) DO NOTHING;
