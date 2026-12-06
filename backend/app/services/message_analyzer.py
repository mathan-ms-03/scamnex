import re
from dataclasses import dataclass, field
from typing import Any, Dict, List

URL_EXTRACT_RE = re.compile(r"https?://[^\s<>\"'\)\]]+|(?:[a-zA-Z0-9-]+\.)+(?:com|in|co\.in|org|net|xyz|top|click|gov\.in|ly|me|io|shop|online|icu)(?:/[^\s<>\"'\)\]]*)?", re.I)
UPI_ID_RE = re.compile(r"\b[a-zA-Z0-9.\-_]{2,64}@(?:okaxis|okicici|okhdfcbank|oksbi|ybl|ibl|axl|paytm|ptyes|upi|apl|icici|sbi|hdfcbank)\b", re.I)
PHONE_RE = re.compile(r"(?:\+91[\-\s]?)?[6-9]\d{9}\b")


@dataclass
class MessageAnalysisOutput:
    extracted_urls: List[str] = field(default_factory=list)
    extracted_upi_ids: List[str] = field(default_factory=list)
    phone_count: int = 0
    detected_languages: List[str] = field(default_factory=list)
    likely_scam_category: str = "General Verification"
    indicators: List[Dict[str, Any]] = field(default_factory=list)


# Rule definitions supporting English, Tamil script, Tanglish (romanized Tamil), and Hindi/Hinglish
MESSAGE_RULES = [
    {
        "code": "MSG_OTP_PIN_HARVEST",
        "title": "Requests OTP, PIN, Password, or Card CVV",
        "severity": "critical",
        "category": "credential_harvesting",
        "scam_category": "Phishing and account takeover attempts",
        "patterns": [
            r"\b(share|send|enter|provide|tell|forward|confirm)\b.{0,30}\b(otp|upi\s*pin|mpin|atm\s*pin|cvv|password|passcode|6[\s-]?digit\s*code)\b",
            r"\b(otp|upi\s*pin|pin|cvv)\b.{0,25}\b(share|send|enter\s*pannunga|pannunga|anuppunga|sollunga|kudunga|bhejo|batao)\b",
            r"(OTP|பின்|கடவுச்சொல்).{0,25}(பகிரவும்|அனுப்பவும்|சொல்லவும்)",
        ],
        "why": "Legitimate banks, payment apps, and support teams NEVER ask for your OTP, UPI PIN, ATM PIN, CVV, or password.",
    },
    {
        "code": "MSG_UPI_RECEIVE_PIN_TRAP",
        "title": "Claims PIN or QR Scan Needed to Receive Money",
        "severity": "critical",
        "category": "upi_deception",
        "scam_category": "UPI payment scams",
        "patterns": [
            r"\b(receive|claim|accept|get|credit)\b.{0,40}\b(enter\s*(your)?\s*(upi\s*)?pin|scan\s*(this|the)?\s*qr|approve\s*(the)?\s*(collect|request|pay))\b",
            r"\b(cashback|refund|prize)\b.{0,35}\b(upi\s*pin|scan\s*qr|collect\s*request)\b",
            r"\b(panam|money|refund|cashback)\b.{0,30}\b(vara|receive|kidaikka)\b.{0,30}\b(pin|qr|scan|approve)\b",
            r"(பணம்\s*பெற|கேஷ்பேக்).{0,35}(PIN|QR|ஸ்கேன்)",
        ],
        "why": "Per RBI and NPCI guidelines, entering a UPI PIN or scanning a payment QR only authorizes OUTGOING payments, never incoming receipts.",
    },
    {
        "code": "MSG_BANK_KYC_SUSPENSION",
        "title": "Bank / KYC / Account Suspension Threat",
        "severity": "high",
        "category": "impersonation_urgency",
        "scam_category": "Fake KYC updates",
        "patterns": [
            r"\b(kyc|ekyc|pan\s*card|aadhaar|yono|netbanking|bank\s*account|sim\s*card|fastag)\b.{0,45}\b(suspend|block|deactivat|freez|expir|update\s*immediately|close\s*today)\b",
            r"\b(account|sim|kyc)\b.{0,30}\b(block\s*aagum|mudakkappadum|band\s*ho\s*jayega)\b",
            r"(வங்கி\s*கணக்கு|KYC|பான்).{0,35}(முடக்கப்படும்|நிறுத்தப்படும்|உடனே\s*புதுப்பிக்கவும்)",
        ],
        "why": "Fear of sudden bank or SIM deactivation is the most common Indian SMS/WhatsApp lure used to drive clicks onto credential-stealing links.",
    },
    {
        "code": "MSG_EXTORTION_DIGITAL_ARREST",
        "title": "Fake Police / Customs / 'Digital Arrest' Threat",
        "severity": "critical",
        "category": "intimidation",
        "scam_category": "Bank impersonation",
        "patterns": [
            r"\b(cbi|ed|ncb|trai|customs|cyber\s*police|crime\s*branch|supreme\s*court|arrest\s*warrant|digital\s*arrest|money\s*laundering|illegal\s*parcel)\b",
            r"\b(aadhaar|sim)\b.{0,30}\b(disconnected\s*in\s*\d+\s*hours|fir\s*registered|warrant)\b",
            r"(சைபர்\s*போலீஸ்|கைது|வழக்கு|சுங்கத்துறை)",
        ],
        "why": "Indian law enforcement and regulators never conduct 'digital arrests' over WhatsApp/Skype or demand money transfers to clear fake cases.",
    },
    {
        "code": "MSG_REMOTE_ACCESS_APP",
        "title": "Requests Installation of Remote Screen-Sharing Apps",
        "severity": "critical",
        "category": "remote_access",
        "scam_category": "Remote-access application scams",
        "patterns": [
            r"\b(anydesk|teamviewer|quicksupport|rustdesk|airdroid|screen\s*share|download\s*apk)\b",
            r"\b(install|download)\b.{0,30}\b(support\s*app|remote\s*app|\.apk)\b",
        ],
        "why": "Remote access apps allow attackers to observe OTP notifications, banking PINs, and execute transactions directly on your device.",
    },
    {
        "code": "MSG_COURIER_DELIVERY_LURE",
        "title": "Fake Courier / Customs / Redelivery Fee Lure",
        "severity": "high",
        "category": "delivery_scam",
        "scam_category": "Courier and delivery scams",
        "patterns": [
            r"\b(india\s*post|indiapost|bluedart|delhivery|dtdc|dhl|fedex|parcel|consignment|shipment)\b.{0,45}\b(incomplete\s*address|wrong\s*address|customs\s*duty|redelivery|held\s*at\s*warehouse|pay\s*(rs|inr|₹)?\s*\d+)\b",
            r"(பார்சல்|கூரியர்).{0,35}(முகவரி|கட்டணம்|சுங்க)",
        ],
        "why": "Scammers send fake parcel alerts asking for small Rs. 15-50 fees to harvest debit/credit card details or push malicious APKs.",
    },
    {
        "code": "MSG_JOB_WFH_TASK_SCAM",
        "title": "Unrealistic Part-Time / Work-From-Home Task Offer",
        "severity": "high",
        "category": "job_scam",
        "scam_category": "Fake work-from-home offers",
        "patterns": [
            r"\b(earn|income|salary|payout)\b.{0,30}\b(rs\.?|inr|₹)\s*\d[\d,]*\s*(per\s*day|daily|weekly|hourly)\b",
            r"\b(like\s*videos|youtube\s*subscribe|google\s*map\s*review|prepaid\s*task|telegram\s*receptionist|work\s*from\s*home|part[\s-]time\s*job)\b",
            r"(வீட்டிலிருந்தே\s*வேலை|தினசரி\s*வருமானம்)",
        ],
        "why": "Prepaid task schemes and unsolicited messages promising high daily payouts for liking posts routinely escalate into major financial losses.",
    },
    {
        "code": "MSG_UPFRONT_FEE_DEMAND",
        "title": "Upfront Registration, Deposit, or Processing Fee Demand",
        "severity": "high",
        "category": "advance_fee",
        "scam_category": "Job and recruitment scams",
        "patterns": [
            r"\b(registration\s*fee|security\s*deposit|onboarding\s*fee|laptop\s*deposit|verification\s*fee|joining\s*fee|processing\s*fee|gst\s*(processing\s*)?fee|claim\s*fee|pay\s*(rs\.?|inr|₹)\s*\d[\d,]*\s*(?:\w+\s+){0,2}(fee|deposit|charge))\b",
            r"(பதிவு\s*கட்டணம்|முன்பணம்)",
        ],
        "why": "Legitimate employers and verified organizations do not demand upfront registration or security deposits from candidates.",
    },
    {
        "code": "MSG_LOTTERY_PRIZE_LURE",
        "title": "Unsolicited Lottery, Prize, or Grant Claim",
        "severity": "high",
        "category": "prize_scam",
        "scam_category": "Lottery and prize scams",
        "patterns": [
            r"\b(congratulations|you\s*(have\s*)?won|lucky\s*draw|kbc\s*lottery|mega\s*prize|bumper\s*offer)\b",
            r"\b(processing\s*fee|gst\s*charge|tax\s*fee)\b.{0,30}\b(claim|prize|winning|reward)\b",
            r"(பரிசு\s*வென்றுள்ளீர்கள்|லாட்டரி)",
        ],
        "why": "Legitimate rewards do not ask winners to pay advance GST, processing fees, or registration charges to unlock winnings.",
    },
    {
        "code": "MSG_URGENCY_PRESSURE",
        "title": "High-Pressure Urgency & Countdown Language",
        "severity": "medium",
        "category": "social_engineering",
        "scam_category": "Phishing and account takeover attempts",
        "patterns": [
            r"\b(within\s*\d+\s*(min|minutes|hrs|hours)|immediately|urgent\s*action|last\s*warning|act\s*now|expires\s*today|final\s*notice)\b",
            r"\b(udane|ippove|seekiram|last\s*chance|turant|abhi)\b",
            r"(உடனடியாக|இன்றே\s*கடைசி|அவசரம்)",
        ],
        "why": "Artificial urgency pushes victims to act before verifying the claim with their bank, employer, or family.",
    },
    {
        "code": "MSG_INVESTMENT_GUARANTEE",
        "title": "Guaranteed High-Return Trading or Crypto Claim",
        "severity": "high",
        "category": "investment_scam",
        "scam_category": "Investment-related deception",
        "patterns": [
            r"\b(guaranteed\s*returns|double\s*your\s*money|100%\s*profit|vip\s*trading\s*group|institutional\s*ipo|daily\s*profit\s*\d+%)\b",
        ],
        "why": "No regulated market investment can guarantee fixed high daily returns without risk.",
    },
    {
        "code": "MSG_GOV_SCHEME_CHALLAN",
        "title": "Unofficial Government Scheme / e-Challan / Electricity Alert",
        "severity": "high",
        "category": "government_impersonation",
        "scam_category": "Fake government schemes",
        "patterns": [
            r"\b(pm\s*kisan|ayushman|free\s*laptop|free\s*recharge|e[\s-]?challan|electricity\s*(power\s*)?disconnect|bijli\s*bill)\b.{0,45}\b(link|tonight|update|apk|register|pay\s*now)\b",
        ],
        "why": "Fake utility disconnection and government subsidy alerts trick users into fake payment forms or malicious APK downloads.",
    },
]


def _detect_languages(text: str) -> List[str]:
    langs: List[str] = []
    if any("\u0B80" <= ch <= "\u0BFF" for ch in text):
        langs.append("Tamil")
    if any("\u0900" <= ch <= "\u097F" for ch in text):
        langs.append("Hindi/Devanagari")
    tanglish_markers = ("anuppunga", "sollunga", "kudunga", "panam", "udane", "ippove", "aagum", "kidaikka", "pannunga", "unga")
    lower = text.lower()
    if any(re.search(rf"\b{m}\b", lower) for m in tanglish_markers):
        langs.append("Tanglish")
    if re.search(r"[a-zA-Z]{3,}", text):
        langs.append("English")
    return langs or ["Unknown"]


def analyze_message(text: str, platform: str = "unknown") -> MessageAnalysisOutput:
    out = MessageAnalysisOutput()
    out.detected_languages = _detect_languages(text)
    out.extracted_urls = list(dict.fromkeys(URL_EXTRACT_RE.findall(text)))
    out.extracted_upi_ids = list(dict.fromkeys(UPI_ID_RE.findall(text)))
    out.phone_count = len(PHONE_RE.findall(text))

    category_votes: Dict[str, int] = {}

    for rule in MESSAGE_RULES:
        matched_snippet = None
        for pat in rule["patterns"]:
            m = re.search(pat, text, flags=re.IGNORECASE | re.DOTALL)
            if m:
                matched_snippet = m.group(0).strip()[:140]
                break
        if matched_snippet:
            out.indicators.append({
                "indicator_code": rule["code"],
                "title": rule["title"],
                "severity": rule["severity"],
                "category": rule["category"],
                "observed_value": matched_snippet,
                "why_it_matters": rule["why"],
                "source_engine": "scamnex_nlp_rules",
            })
            cat = rule["scam_category"]
            weight = 3 if rule["severity"] == "critical" else 2 if rule["severity"] == "high" else 1
            category_votes[cat] = category_votes.get(cat, 0) + weight

    if out.extracted_upi_ids and out.indicators:
        out.indicators.append({
            "indicator_code": "MSG_EMBEDDED_UPI_HANDLE",
            "title": "Contains Direct Payment UPI Handle Alongside Urgency/Offer",
            "severity": "medium",
            "category": "payment_indicator",
            "observed_value": ", ".join(out.extracted_upi_ids[:3]),
            "why_it_matters": "Verify that any UPI handle belongs to a confirmed person or official merchant before sending money.",
            "source_engine": "scamnex_nlp_rules",
        })

    if category_votes:
        out.likely_scam_category = max(category_votes.items(), key=lambda kv: kv[1])[0]
    elif out.extracted_urls:
        out.likely_scam_category = "Phishing and account takeover attempts"
    else:
        out.likely_scam_category = "No Known Scam Pattern"

    return out
