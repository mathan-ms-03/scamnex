from typing import Any, Dict, List

INDIA_SCAM_CATEGORIES: List[Dict[str, Any]] = [
    {
        "id": "cat-01",
        "slug": "upi-payment-scams",
        "title": "UPI Payment Scams",
        "title_ta": "UPI பணம் செலுத்தும் மோசடிகள்",
        "severity": "critical",
        "description": "Fraudsters exploit UPI Collect requests, fake cashback links, and screen-sharing tricks to push victims into authorizing outgoing payments while believing they are receiving money.",
        "description_ta": "பணம் பெறுவதாக நம்பவைத்து, UPI Collect கோரிக்கைகள் அல்லது போலி கேஷ்பேக் இணைப்புகள் மூலம் பயனர்களை PIN உள்ளிடச் செய்து பணம் திருடும் மோசடி.",
        "warning_signs": [
            "Caller or message tells you to enter your UPI PIN to receive a refund, prize, or OLX/marketplace payment.",
            "Unexpected 'Collect / Pay Request' popup on your UPI app with unfamiliar merchant or personal VPA.",
            "Urgency to approve within seconds before a supposed offer expires."
        ],
        "example_scenario": "Labeled Demo Scenario: A buyer on a classifieds site claims they sent Rs. 8,000 via UPI and asks you to tap 'Pay' and enter your UPI PIN on a collect request to 'accept' the amount.",
        "detection_indicators": ["upi://pay URI parameters (pa, pn, am, cu)", "Collect-request urgency wording", "PIN-to-receive contradiction"],
        "prevention_tips": [
            "You NEVER need to enter a UPI PIN or scan a QR code to RECEIVE money.",
            "Decline unknown UPI Collect requests immediately and verify the payee name and amount carefully.",
            "Enable app lock and transaction limits on your UPI application."
        ],
        "official_resources": [
            {"name": "RBI Kehta Hai - Safe Digital Transactions", "url": "https://www.rbi.org.in/"},
            {"name": "NPCI UPI Safety Guidelines", "url": "https://www.npci.org.in/what-we-do/upi/product-overview"},
            {"name": "National Cyber Crime Reporting Portal (1930)", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-02",
        "slug": "fake-kyc-updates",
        "title": "Fake KYC Updates",
        "title_ta": "போலி KYC புதுப்பிப்பு மோசடிகள்",
        "severity": "high",
        "description": "SMS, WhatsApp, or calls claiming your bank account, SIM card, FASTag, or wallet will be blocked today unless you complete KYC via a link or APK download.",
        "description_ta": "உங்கள் வங்கிக் கணக்கு, SIM கார்டு அல்லது வாலட் இன்று முடக்கப்படும் என பயமுறுத்தி போலி இணைப்பு வழியாக KYC தகவல்களைத் திருடும் மோசடி.",
        "warning_signs": [
            "Shortened URLs or unofficial domains containing bank names plus 'kyc-update' or 'pan-verify'.",
            "Threats of immediate account suspension within 2-24 hours.",
            "Requests for netbanking credentials, debit card CVV, or OTP."
        ],
        "example_scenario": "Labeled Demo Scenario: 'Dear User, your bank KYC expired today. Update PAN immediately at bit.ly/demo-kyc-verify to stop account block.'",
        "detection_indicators": ["Shortened URLs", "Brand typosquatting", "Suspension urgency + KYC/PAN keywords"],
        "prevention_tips": [
            "Never update KYC through SMS/WhatsApp links; visit your bank's official app or nearest branch directly.",
            "Banks and RBI-regulated entities never ask for OTP, PIN, or CVV via phone or SMS."
        ],
        "official_resources": [
            {"name": "RBI Advisory on KYC Frauds", "url": "https://www.rbi.org.in/"},
            {"name": "Cybercrime Helpline 1930", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-03",
        "slug": "bank-impersonation",
        "title": "Bank Impersonation",
        "title_ta": "வங்கி அதிகாரி ஆள்மாறாட்டம்",
        "severity": "critical",
        "description": "Attackers pose as bank fraud-desk officers, credit-card reward teams, or RBI officials to extract OTPs, card numbers, or remote access.",
        "description_ta": "வங்கி பாதுகாப்பு அதிகாரி அல்லது RBI பிரதிநிதி போல நடித்து OTP, கார்டு விவரங்கள் அல்லது தொலைதூர அணுகலைப் பெறும் மோசடி.",
        "warning_signs": [
            "Calls from personal 10-digit mobile numbers claiming to be bank headquarters.",
            "Claims of unauthorized international charges requiring an OTP to 'cancel'.",
            "Lookalike login pages hosted on .xyz, .top, or unrelated domains."
        ],
        "example_scenario": "Labeled Demo Scenario: Someone calls claiming Rs. 49,000 is being debited from your card and asks you to read out the 'cancellation OTP'.",
        "detection_indicators": ["Brand name mismatch in domain/email", "OTP cancellation pretext", "Fear-based countdown"],
        "prevention_tips": [
            "Hang up and call ONLY the official customer number printed on the back of your card or inside your banking app.",
            "An OTP authorizes transactions; there is no 'cancellation OTP'."
        ],
        "official_resources": [
            {"name": "RBI Ombudsman & Consumer Education", "url": "https://cms.rbi.org.in/"},
            {"name": "Cybercrime Portal", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-04",
        "slug": "fake-customer-care-numbers",
        "title": "Fake Customer-Care Numbers",
        "title_ta": "போலி வாடிக்கையாளர் சேவை எண்கள்",
        "severity": "high",
        "description": "Scammers poison search-engine listings, maps, or social media replies with fraudulent helpline numbers for banks, airlines, couriers, and liquor/hotel bookings.",
        "description_ta": "தேடுபொறிகள் மற்றும் சமூக ஊடகங்களில் வங்கிகள், கூரியர் அல்லது நிறுவனங்களின் பெயரில் போலி உதவி எண்களைப் பதிவிட்டு ஏமாற்றும் முறை.",
        "warning_signs": [
            "Customer care found via random social comments or sponsored snippets rather than the official website.",
            "Representative asks you to download AnyDesk/TeamViewer or scan a QR code for refund."
        ],
        "example_scenario": "Labeled Demo Scenario: Searching for a parcel helpline leads to a fake number whose agent asks for Rs. 5 'token payment' via UPI link.",
        "detection_indicators": ["Unverified contact numbers in screenshots", "Remote access + refund instructions"],
        "prevention_tips": [
            "Use official in-app support or verified `.gov.in` / official brand websites only.",
            "Never call numbers pasted in public comment sections."
        ],
        "official_resources": [
            {"name": "Chakshu - Sanchar Saathi Fraud Reporting", "url": "https://sancharsaathi.gov.in/"},
            {"name": "Cybercrime Portal", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-05",
        "slug": "job-and-recruitment-scams",
        "title": "Job and Recruitment Scams",
        "title_ta": "போலி வேலைவாய்ப்பு மோசடிகள்",
        "severity": "high",
        "description": "Fraudulent HR emails or WhatsApp offers promising interviews at reputable companies after paying registration, laptop security, or document verification fees.",
        "description_ta": "பிரபல நிறுவனங்களில் வேலை வாங்கித் தருவதாகக் கூறி பதிவுக் கட்டணம் அல்லது பயிற்சி கட்டணம் வசூலிக்கும் மோசடி.",
        "warning_signs": [
            "Offer letter sent from free Gmail/Outlook addresses instead of verified corporate domains.",
            "Demands for refundable security deposit, background-check fee, or Aadhaar/PAN images before interview."
        ],
        "example_scenario": "Labeled Demo Scenario: An email from 'hr.techcorp.careers@gmail.com' guarantees immediate selection if Rs. 2,499 processing fee is paid via UPI.",
        "detection_indicators": ["Free webmail HR sender", "Upfront fee demands", "Zero-interview instant selection"],
        "prevention_tips": [
            "Legitimate employers do not charge candidates fees for interviews, onboarding, or laptop shipping.",
            "Verify job postings directly on the company's official careers portal."
        ],
        "official_resources": [
            {"name": "National Cyber Crime Portal", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-06",
        "slug": "fake-work-from-home-offers",
        "title": "Fake Work-From-Home / Task Scams",
        "title_ta": "வீட்டிலிருந்து வேலை / டாஸ்க் மோசடிகள்",
        "severity": "high",
        "description": "Part-time task schemes on WhatsApp and Telegram paying tiny initial rewards for liking videos or rating hotels, then trapping victims in escalating 'prepaid merchant tasks'.",
        "description_ta": "வீடியோக்களுக்கு லைக் போட்டு தினமும் ரூ.5,000 சம்பாதிக்கலாம் என ஆசை காட்டி, பின்னர் முன்பணம் செலுத்தச் சொல்லி ஏமாற்றும் டாஸ்க் மோசடி.",
        "warning_signs": [
            "Unsolicited WhatsApp/Telegram messages offering Rs. 2,000-10,000 daily for simple clicks.",
            "Moving conversation to Telegram groups with fake 'VIP task' deposit tiers."
        ],
        "example_scenario": "Labeled Demo Scenario: After earning Rs. 300 for three YouTube likes, you are told to deposit Rs. 5,000 to unlock a Rs. 7,500 'merchant order'.",
        "detection_indicators": ["Unrealistic daily income claims", "Telegram/WhatsApp task recruitment", "Prepaid deposit requirement"],
        "prevention_tips": [
            "Never pay money to unlock salaries, tasks, or commissions.",
            "Ignore unsolicited international or unknown-number recruitment messages."
        ],
        "official_resources": [
            {"name": "CERT-In Security Advisories", "url": "https://www.cert-in.org.in/"},
            {"name": "Cybercrime 1930", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-07",
        "slug": "online-shopping-scams",
        "title": "Online Shopping Scams",
        "title_ta": "ஆன்லைன் ஷாப்பிங் மோசடிகள்",
        "severity": "medium",
        "description": "Clone storefronts and social-media ads advertising branded electronics or ethnic wear at 80-90% discounts that accept prepaid UPI/card payments and never deliver genuine goods.",
        "description_ta": "80-90% தள்ளுபடியில் பொருட்கள் தருவதாக போலி இணையதளங்கள் மற்றும் விளம்பரங்கள் மூலம் பணம் பறிக்கும் மோசடி.",
        "warning_signs": [
            "Newly registered domain imitating well-known e-commerce brands.",
            "Unrealistic 85% clearance pricing, no Cash-on-Delivery option, broken customer support links."
        ],
        "example_scenario": "Labeled Demo Scenario: A lookalike storefront 'flipkart-festive-sale.shop' offers flagship phones at Rs. 4,999 with prepaid UPI-only checkout.",
        "detection_indicators": ["Brand typosquatting", "Suspicious TLD", "Extreme discount bait"],
        "prevention_tips": [
            "Check domain spelling carefully and verify seller history independently.",
            "Avoid entering card or UPI credentials on unfamiliar ad-linked stores."
        ],
        "official_resources": [
            {"name": "National Consumer Helpline (1915)", "url": "https://consumerhelpline.gov.in/"},
            {"name": "Cybercrime Portal", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-08",
        "slug": "courier-and-delivery-scams",
        "title": "Courier and Delivery Scams",
        "title_ta": "கூரியர் மற்றும் டெலிவரி மோசடிகள்",
        "severity": "high",
        "description": "Fake India Post or private courier alerts claiming an incomplete address or illegal parcel/customs hold, aiming to steal card details or scare victims into paying penalties.",
        "description_ta": "உங்கள் பார்சலில் முகவரி இல்லை அல்லது சுங்கக் கட்டணம் நிலுவையில் உள்ளது எனப் போலி SMS அனுப்பி பணம் மற்றும் கார்டு விவரம் திருடும் மோசடி.",
        "warning_signs": [
            "SMS asking to pay Rs. 15-50 redelivery fee on an unofficial tracking domain.",
            "Calls claiming a parcel in your name contains illegal items ('digital arrest' extortion variant)."
        ],
        "example_scenario": "Labeled Demo Scenario: 'IndiaPost: Package held at warehouse due to wrong address. Update in 24h at indiapost-track-in.top'.",
        "detection_indicators": ["Courier brand impersonation", "Small-fee card harvesting lure", "Suspicious TLD"],
        "prevention_tips": [
            "Track shipments only on official courier websites (e.g., indiapost.gov.in).",
            "Police, customs, and CBI never conduct 'digital arrests' or demand bail over video calls."
        ],
        "official_resources": [
            {"name": "India Post Official Portal", "url": "https://www.indiapost.gov.in/"},
            {"name": "Cybercrime Portal", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-09",
        "slug": "lottery-and-prize-scams",
        "title": "Lottery and Prize Scams",
        "title_ta": "லாட்டரி மற்றும் பரிசு மோசடிகள்",
        "severity": "medium",
        "description": "Messages claiming you won a mega prize, KBC lottery, car, or festival lucky draw, then demanding GST, processing fees, or registration charges upfront.",
        "description_ta": "நீங்கள் கோடி ரூபாய் லாட்டரி அல்லது பரிசு வென்றுள்ளீர்கள் எனக் கூறி GST அல்லது பதிவுக் கட்டணம் கேட்கும் மோசடி.",
        "warning_signs": [
            "Winning a contest you never entered.",
            "Being asked to pay 'tax/GST/processing fee' before receiving prize money."
        ],
        "example_scenario": "Labeled Demo Scenario: WhatsApp voice note with a forged certificate claiming a Rs. 25 lakh lucky draw win upon paying Rs. 4,000 GST.",
        "detection_indicators": ["Lottery/prize keywords", "Advance fee demand", "Forged certificate/logo screenshots"],
        "prevention_tips": [
            "Legitimate prizes never require advance fee transfers via UPI or gift cards.",
            "Remember: you cannot win a lottery you never entered."
        ],
        "official_resources": [
            {"name": "Cybercrime Portal", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-10",
        "slug": "social-media-impersonation",
        "title": "Social Media Impersonation",
        "title_ta": "சமூக ஊடக ஆள்மாறாட்டம்",
        "severity": "high",
        "description": "Cloned Instagram, Facebook, or WhatsApp accounts using a friend's or executive's profile photo to ask for emergency medical transfers or hijack your account via 'verification codes'.",
        "description_ta": "நண்பர்கள் அல்லது மேலதிகாரிகளின் புகைப்படத்தைப் பயன்படுத்தி போலி கணக்கு தொடங்கி அவசரப் பண உதவி கேட்கும் மோசடி.",
        "warning_signs": [
            "Sudden WhatsApp/Instagram message from a 'new number' or duplicate account asking for urgent UPI transfer.",
            "Request to forward a 6-digit SMS code so they can 'recover' their account (actually hijacks yours)."
        ],
        "example_scenario": "Labeled Demo Scenario: A cloned profile of a colleague says their UPI limit is exhausted and asks you to transfer Rs. 15,000 to a third-party number.",
        "detection_indicators": ["Urgent personal transfer request", "Third-party payment handle", "OTP/verification forwarding lure"],
        "prevention_tips": [
            "Always call the person on their known verified phone number before transferring money.",
            "Enable two-step verification on WhatsApp, Instagram, and email."
        ],
        "official_resources": [
            {"name": "Cyber Dost (MHA) Official Awareness", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-11",
        "slug": "investment-related-deception",
        "title": "Investment & Trading Deception",
        "title_ta": "போலி முதலீட்டு மோசடிகள்",
        "severity": "critical",
        "description": "Fake WhatsApp/Telegram stock-tip groups, bogus IPO institutional apps, and crypto platforms showing fabricated profits on fake dashboards before blocking withdrawals.",
        "description_ta": "குறுகிய காலத்தில் அதிக லாபம் தருவதாக போலி பங்குச்சந்தை செயலிகள் மற்றும் WhatsApp குழுக்கள் மூலம் முதலீட்டைப் பறிக்கும் மோசடி.",
        "warning_signs": [
            "Promises of guaranteed 20-300% returns with zero risk.",
            "Downloading APK files outside Play Store/App Store or transferring money to unrelated personal/shell accounts."
        ],
        "example_scenario": "Labeled Demo Scenario: Added to a VIP trading group led by a fake analyst using a cloned brokerage app that asks for 20% 'withdrawal tax'.",
        "detection_indicators": ["Guaranteed return claims", "Sideloaded APK prompts", "Fake withdrawal fee"],
        "prevention_tips": [
            "Verify SEBI registration of investment advisors and brokers on sebi.gov.in.",
            "Never transfer investment capital to personal bank accounts or unknown UPI IDs."
        ],
        "official_resources": [
            {"name": "SEBI Investor Portal", "url": "https://investor.sebi.gov.in/"},
            {"name": "Cybercrime 1930", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-12",
        "slug": "remote-access-app-scams",
        "title": "Remote-Access Application Scams",
        "title_ta": "தொலைதூர அணுகல் செயலி மோசடிகள்",
        "severity": "critical",
        "description": "Scammers trick victims into installing screen-sharing or remote-control tools (AnyDesk, TeamViewer, QuickSupport, RustDesk) to steal banking OTPs and execute transfers.",
        "description_ta": "AnyDesk, TeamViewer போன்ற செயலிகளைப் பதிவிறக்கச் சொல்லி, உங்கள் மொபைல் திரையைப் பார்த்து பணம் திருடும் மோசடி.",
        "warning_signs": [
            "Caller insists you install a support app and read out a 9-digit pairing code.",
            "Claiming remote access is needed to unblock SIM, verify KYC, or process a refund."
        ],
        "example_scenario": "Labeled Demo Scenario: Fake customer-care agent tells you to open QuickSupport and share the screen code so they can 'refund' Rs. 999.",
        "detection_indicators": ["Mention of AnyDesk/TeamViewer/QuickSupport/RustDesk", "Screen code sharing prompt"],
        "prevention_tips": [
            "Never install remote-access or screen-sharing apps on instructions from callers.",
            "Uninstall any unexpected remote app immediately and disable screen sharing before opening banking apps."
        ],
        "official_resources": [
            {"name": "RBI Safe Banking Advisories", "url": "https://www.rbi.org.in/"},
            {"name": "CERT-In Advisories", "url": "https://www.cert-in.org.in/"}
        ]
    },
    {
        "id": "cat-13",
        "slug": "qr-payment-deception",
        "title": "QR Payment Deception",
        "title_ta": "QR குறியீடு பண மோசடி",
        "severity": "critical",
        "description": "Attackers send QR codes over WhatsApp or physical stickers claiming scanning them deposits money, whereas scanning a `upi://pay` QR initiates an outgoing debit.",
        "description_ta": "பணம் பெறுவதற்கு QR குறியீட்டை ஸ்கேன் செய்யச் சொல்லி ஏமாற்றி, பணத்தை வெளியே அனுப்ப வைக்கும் மோசடி.",
        "warning_signs": [
            "Someone sends a QR code asking you to scan it to receive rent, refund, or marketplace payment.",
            "QR image already embeds a preset high rupee amount (`am=`) or suspicious payee VPA."
        ],
        "example_scenario": "Labeled Demo Scenario: A fake army-officer buyer sends a QR code labeled 'Receive Rs. 12,000' and tells you to enter your PIN.",
        "detection_indicators": ["upi://pay payload inside image QR", "Claim of receiving money via QR scan"],
        "prevention_tips": [
            "Scanning a QR code and entering your UPI PIN ONLY sends money out of your account.",
            "Always inspect the decoded payee name and amount before ever confirming a QR scan."
        ],
        "official_resources": [
            {"name": "RBI Kehta Hai - QR Code Warning", "url": "https://www.rbi.org.in/"},
            {"name": "NPCI", "url": "https://www.npci.org.in/"}
        ]
    },
    {
        "id": "cat-14",
        "slug": "fake-government-schemes",
        "title": "Fake Government Schemes & Challan Scams",
        "title_ta": "போலி அரசு திட்டம் மற்றும் சலான் மோசடிகள்",
        "severity": "high",
        "description": "Fraudulent websites impersonating PM Kisan, Ayushman Bharat, traffic e-Challan, electricity discoms, or income-tax refunds to harvest Aadhaar/bank data or push malicious `.apk` files.",
        "description_ta": "அரசு நலத்திட்டங்கள், போக்குவரத்து அபராதம் (e-Challan) அல்லது மின் கட்டணத் தள்ளுபடி பெயரில் போலி இணைப்புகள் மற்றும் APK கோப்புகளை அனுப்பும் மோசடி.",
        "warning_signs": [
            "Scheme portal hosted on `.com`, `.xyz`, or `.blogspot` instead of authentic `.gov.in` / `.nic.in`.",
            "WhatsApp message sending an `.apk` installer named `PM-Kisan.apk` or `eChallan.apk`."
        ],
        "example_scenario": "Labeled Demo Scenario: 'Free Laptop Yojana registration closes tonight! Apply on gov-india-scheme.xyz and pay Rs. 199 verification fee.'",
        "detection_indicators": ["Government keywords on non-.gov.in domain", "Malicious APK attachment lure"],
        "prevention_tips": [
            "Verify government schemes only on official `.gov.in` or `.nic.in` portals.",
            "Never install `.apk` files sent through WhatsApp or Telegram."
        ],
        "official_resources": [
            {"name": "PIB Fact Check", "url": "https://factcheck.pib.gov.in/"},
            {"name": "Cybercrime Portal", "url": "https://cybercrime.gov.in/"}
        ]
    },
    {
        "id": "cat-15",
        "slug": "phishing-and-account-takeover",
        "title": "Phishing & Account Takeover",
        "title_ta": "ஃபிஷிங் மற்றும் கணக்கு அபகரிப்பு",
        "severity": "critical",
        "description": "Credential-harvesting pages and spoofed emails mimicking email providers, cloud drives, telecom portals, or social platforms to hijack passwords and MFA tokens.",
        "description_ta": "பயனரின் கடவுச்சொல் மற்றும் கணக்கு அணுகலைத் திருட போலி உள்நுழைவுப் பக்கங்கள் மற்றும் மின்னஞ்சல்களை அனுப்பும் மோசடி.",
        "warning_signs": [
            "Lookalike domain using punycode or subtle character swaps (`rn` for `m`, `1` for `l`).",
            "Urgent password-reset or mailbox-full alert from mismatched Reply-To addresses."
        ],
        "example_scenario": "Labeled Demo Scenario: Email claiming 'Your corporate mailbox is suspended; verify password within 2 hours' linking to an external form.",
        "detection_indicators": ["Punycode/homograph characters", "Reply-To mismatch", "Credential harvesting form"],
        "prevention_tips": [
            "Use a password manager (it will not autofill on lookalike phishing domains).",
            "Protect critical accounts with app-based MFA or hardware security keys."
        ],
        "official_resources": [
            {"name": "CERT-In Best Practices", "url": "https://www.cert-in.org.in/"},
            {"name": "Cybercrime Portal", "url": "https://cybercrime.gov.in/"}
        ]
    }
]

UPI_SAFETY_ASSISTANT: Dict[str, Any] = {
    "title": "RBI-Grounded UPI Safety Assistant",
    "source_attribution": "Based on Reserve Bank of India (RBI Kehta Hai) & NPCI public consumer awareness principles.",
    "golden_rules": [
        {
            "rule": "PIN is ONLY for Sending Money",
            "detail": "Receiving money via UPI NEVER requires scanning a QR code, tapping 'Pay', or entering your UPI PIN."
        },
        {
            "rule": "Beware of Collect Requests Disguised as Refunds",
            "detail": "If someone claims they are sending you a refund or cashback and you see an incoming 'Approve / Pay' notification, declining it prevents an outgoing debit."
        },
        {
            "rule": "Verify Payee Name & Amount Inside the App",
            "detail": "Always verify the registered banking name (`pn`) and exact rupee amount (`am`) displayed inside your official UPI app before authorizing."
        },
        {
            "rule": "Protect OTP, PIN & Screen Access",
            "detail": "Never share your UPI PIN, OTP, or phone screen via AnyDesk/TeamViewer with anyone claiming to be bank support or a buyer."
        },
        {
            "rule": "Immediate Reporting for Fraudulent UPI Debits",
            "detail": "Immediately alert your bank/UPI PSP app, call India Cybercrime Helpline 1930, and file details at https://cybercrime.gov.in/ with transaction UTR/reference ID."
        }
    ],
    "interactive_checks": [
        {
            "scenario": "Someone wants to send me money and sent me a QR code to scan.",
            "assessment": "High Scam Risk — Do NOT scan or enter UPI PIN.",
            "guidance": "Scanning a QR code initiates an outgoing payment, not an incoming receipt. Share only your UPI ID or wait for a normal credit alert without entering any PIN."
        },
        {
            "scenario": "I received a UPI Collect Request for Rs. 2,500 labeled 'Cashback Prize'.",
            "assessment": "High Scam Risk — Decline Immediately.",
            "guidance": "Approving a collect request deducts money from your bank account. Legitimate cashback credits automatically without PIN entry."
        },
        {
            "scenario": "A merchant at a physical shop displayed a QR code and my app shows a different person's name.",
            "assessment": "Needs Verification — Pause Before Paying.",
            "guidance": "Confirm with the shop owner why the displayed VPA/payee name differs (stickers are sometimes swapped over merchant standees)."
        }
    ]
}

MULTILINGUAL_SUMMARIES = {
    "en": {
        "High Risk": "SCAMNEX identified multiple strong scam or phishing indicators in this submission. Do not click links, transfer funds, scan payment QRs, or share OTP/PIN details.",
        "Suspicious": "SCAMNEX detected notable suspicious patterns commonly used in digital deception. Pause and verify independently through official channels before acting.",
        "Needs Verification": "Some caution signals or unverified elements were observed. Treat with care and verify the sender or domain independently before proceeding.",
        "No Known Threat Detected": "No known scam signatures or threat matches were found across the executed checks. Note: Absence of known threat matches does not guarantee safety—new or targeted scams may not yet be flagged."
    },
    "ta": {
        "High Risk": "இந்த உள்ளடக்கத்தில் பல ஆபத்தான மோசடி அறிகுறிகள் கண்டறியப்பட்டுள்ளன. இணைப்புகளைக் கிளிக் செய்யாதீர்கள், பணம் அனுப்பாதீர்கள், OTP அல்லது UPI PIN-ஐப் பகிராதீர்கள்.",
        "Suspicious": "டிஜிட்டல் மோசடிகளில் பொதுவாகப் பயன்படுத்தப்படும் சந்தேகத்திற்குரிய அறிகுறிகள் இதில் உள்ளன. அதிகாரப்பூர்வ வழிகளில் சரிபார்த்த பிறகே செயல்படவும்.",
        "Needs Verification": "சில எச்சரிக்கை அறிகுறிகள் காணப்படுகின்றன. தொடர்வதற்கு முன் அனுப்புநர் மற்றும் இணைய முகவரியை சுயாதீனமாகச் சரிபார்க்கவும்.",
        "No Known Threat Detected": "நடத்தப்பட்ட சோதனைகளில் அறியப்பட்ட மோசடி அறிகுறிகள் எதுவும் கண்டறியப்படவில்லை. குறிப்பு: இது முழுமையான பாதுகாப்புக்கான உத்தரவாதம் அல்ல; புதிய மோசடிகள் இன்னும் பட்டியலிடப்படாமல் இருக்கலாம்."
    },
    "tanglish": {
        "High Risk": "Idhula neraya strong scam & phishing indicators iruku. Link-a click pannadhinga, money transfer pannadhinga, OTP or UPI PIN yaarkittayum share pannadhinga.",
        "Suspicious": "Indha message/link-la scam patterns irukra maari theriyudhu. Official website or bank number moolama verify pannitu dhaan next step edukka-num.",
        "Needs Verification": "Konjam caution signals iruku. Sender-aum domain-aum nalla check pannitu confirm pannunga.",
        "No Known Threat Detected": "Namma check panna rules-la known threat edhuvum kidaikala. Aana idhu 100% safe nu artham illa — puthu scams innum list-la varama irukalam, eppovum careful-a irunga."
    },
    "hi": {
        "High Risk": "SCAMNEX ने इसमें कई गंभीर धोखाधड़ी और फ़िशिंग संकेत पाए हैं। किसी भी लिंक पर क्लिक न करें, पैसे न भेजें और OTP या UPI PIN साझा न करें।",
        "Suspicious": "इसमें डिजिटल धोखाधड़ी से जुड़े संदिग्ध पैटर्न मिले हैं। आगे बढ़ने से पहले आधिकारिक माध्यमों से स्वतंत्र रूप से जांच करें।",
        "Needs Verification": "कुछ चेतावनी संकेत दिखाई दिए हैं। कृपया भेजने वाले और वेबसाइट की अलग से पुष्टि करने के बाद ही कोई कार्रवाई करें।",
        "No Known Threat Detected": "चलाए गए जांच नियमों में कोई ज्ञात खतरा नहीं मिला। ध्यान दें: यह पूर्ण सुरक्षा की गारंटी नहीं है—नए या निजी घोटाले अभी भी मौजूद हो सकते हैं।"
    }
}
