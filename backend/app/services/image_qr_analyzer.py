import io
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

import cv2
import numpy as np
from PIL import Image, UnidentifiedImageError

from app.core.config import get_settings
from app.services.message_analyzer import analyze_message

settings = get_settings()

ALLOWED_PIL_FORMATS = {"JPEG", "PNG", "WEBP"}

_ocr_engine = None


def _get_ocr_engine():
    global _ocr_engine
    if _ocr_engine is None:
        try:
            from rapidocr_onnxruntime import RapidOCR
            _ocr_engine = RapidOCR()
        except Exception:
            _ocr_engine = False
    return _ocr_engine if _ocr_engine is not False else None


def parse_upi_uri(uri: str) -> Optional[Dict[str, Any]]:
    if not uri.lower().startswith("upi://"):
        return None
    parsed = urlparse(uri)
    qs = parse_qs(parsed.query)
    return {
        "scheme": "upi",
        "action": parsed.netloc or "pay",
        "payee_vpa": qs.get("pa", [""])[0],
        "payee_name": qs.get("pn", [""])[0],
        "amount": qs.get("am", [""])[0],
        "currency": qs.get("cu", ["INR"])[0],
        "note": qs.get("tn", [""])[0],
        "merchant_code": qs.get("mc", [""])[0],
    }


@dataclass
class ImageQrAnalysisOutput:
    valid: bool = False
    error_message: Optional[str] = None
    image_format: Optional[str] = None
    width: int = 0
    height: int = 0
    exif_summary: Dict[str, str] = field(default_factory=dict)
    ocr_text: str = ""
    ocr_engine_status: str = "not_run"
    qr_payloads: List[str] = field(default_factory=list)
    upi_details: List[Dict[str, Any]] = field(default_factory=list)
    extracted_urls: List[str] = field(default_factory=list)
    indicators: List[Dict[str, Any]] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    likely_scam_category: str = "Image / Screenshot Verification"


def validate_and_analyze_image(file_bytes: bytes, filename: str = "upload.png", mode: str = "image") -> ImageQrAnalysisOutput:
    out = ImageQrAnalysisOutput()

    if not file_bytes:
        out.error_message = "Empty file uploaded."
        return out

    if len(file_bytes) > settings.max_upload_bytes:
        out.error_message = f"File exceeds maximum allowed limit of {settings.MAX_UPLOAD_SIZE_MB} MB."
        return out

    # Validate magic bytes & image structure safely using Pillow
    try:
        with Image.open(io.BytesIO(file_bytes)) as img_verify:
            img_verify.verify()
        with Image.open(io.BytesIO(file_bytes)) as img:
            fmt = (img.format or "").upper()
            if fmt not in ALLOWED_PIL_FORMATS:
                out.error_message = f"Unsupported image format '{fmt}'. Allowed formats: JPG, PNG, WEBP."
                return out
            out.image_format = fmt
            out.width, out.height = img.size
            if out.width > 12000 or out.height > 12000:
                out.error_message = "Image dimensions exceed safe processing bounds."
                return out

            exif = img.getexif()
            if exif:
                software = exif.get(305)
                if software:
                    out.exif_summary["software"] = str(software)[:80]
                    if any(ed in str(software).lower() for ed in ("photoshop", "gimp", "canva", "picsart", "snapseed")):
                        out.indicators.append({
                            "indicator_code": "IMG_EDITING_SOFTWARE_EXIF",
                            "title": "Image Metadata References Photo-Editing Software",
                            "severity": "medium",
                            "category": "image_authenticity",
                            "observed_value": str(software)[:80],
                            "why_it_matters": "Payment confirmations or bank notices showing editing software metadata may have been altered.",
                            "source_engine": "scamnex_image_forensics",
                        })

            rgb_img = img.convert("RGB")
            np_img = np.array(rgb_img)
    except (UnidentifiedImageError, Exception):
        out.error_message = "Uploaded file is not a valid JPG, PNG, or WEBP image."
        return out

    out.valid = True

    # 1. QR Code Detection & Decoding via OpenCV (zero external binary deps)
    try:
        bgr = cv2.cvtColor(np_img, cv2.COLOR_RGB2BGR)
        detector = cv2.QRCodeDetector()
        ok, decoded_info, _, _ = detector.detectAndDecodeMulti(bgr)
        if ok and decoded_info:
            for item in decoded_info:
                if item and item.strip():
                    out.qr_payloads.append(item.strip())
        if not out.qr_payloads:
            single, _, _ = detector.detectAndDecode(bgr)
            if single and single.strip():
                out.qr_payloads.append(single.strip())
    except Exception:
        pass

    # Process decoded QR payloads (never executed automatically)
    for payload in out.qr_payloads:
        upi = parse_upi_uri(payload)
        if upi:
            out.upi_details.append(upi)
            out.likely_scam_category = "QR payment deception"
            amount_str = f"Preset Amount: Rs. {upi['amount']}" if upi.get("amount") else "Amount editable / open"
            out.indicators.append({
                "indicator_code": "QR_UPI_PAYMENT_INITIATOR",
                "title": "QR Code Initiates an Outgoing UPI Payment",
                "severity": "high",
                "category": "qr_upi_safety",
                "observed_value": f"Payee VPA: {upi.get('payee_vpa') or 'Unknown'} | {amount_str}",
                "why_it_matters": (
                    "Scanning a UPI QR code initiates a payment FROM your account. You NEVER scan a QR code or enter a UPI PIN to receive money. "
                    "Always verify the payee name and exact amount before approving."
                ),
                "source_engine": "scamnex_qr_inspector",
            })
            upi_text_blob = f"{upi.get('payee_vpa', '')} {upi.get('payee_name', '')} {upi.get('note', '')}".lower()
            if upi.get("amount") or any(w in upi_text_blob for w in ("refund", "cashback", "prize", "support", "helpdesk", "kyc", "trap", "claim")):
                out.indicators.append({
                    "indicator_code": "QR_UPI_PRESET_OR_PRETEXT_ALERT",
                    "title": "UPI QR Embeds Preset Amount or Refund/Support Pretext",
                    "severity": "high",
                    "category": "qr_upi_safety",
                    "observed_value": f"Name: {upi.get('payee_name') or 'Unknown'} | {amount_str}",
                    "why_it_matters": "Fraudsters encode preset rupee amounts and names like 'Support' or 'Refund' inside QR codes to trick victims into paying while thinking they are claiming a refund.",
                    "source_engine": "scamnex_qr_inspector",
                })
        elif payload.lower().startswith(("http://", "https://")) or "." in payload.split("/")[0]:
            out.extracted_urls.append(payload)
            out.indicators.append({
                "indicator_code": "QR_CONTAINS_URL",
                "title": "QR Code Redirects to an External Website Link",
                "severity": "medium",
                "category": "qr_url_safety",
                "observed_value": payload[:180],
                "why_it_matters": "QR codes hide the destination URL until scanned (quishing). SCAMNEX has extracted the URL for safe inspection without visiting it in your browser.",
                "source_engine": "scamnex_qr_inspector",
            })

    # 2. Offline OCR Extraction
    if mode != "qr_only":
        ocr = _get_ocr_engine()
        if ocr is not None:
            try:
                res, _ = ocr(np_img)
                if res:
                    lines = [item[1] for item in res if len(item) >= 2 and item[1]]
                    out.ocr_text = "\n".join(lines).strip()
                out.ocr_engine_status = "executed"
            except Exception:
                out.ocr_engine_status = "error"
        else:
            out.ocr_engine_status = "unavailable"

    # 3. Analyze OCR text for social engineering & payment screenshot deception
    if out.ocr_text:
        msg_res = analyze_message(out.ocr_text, platform="screenshot")
        out.indicators.extend(msg_res.indicators)
        for u in msg_res.extracted_urls:
            if u not in out.extracted_urls:
                out.extracted_urls.append(u)
        if msg_res.likely_scam_category != "No Known Scam Pattern" and not out.upi_details:
            out.likely_scam_category = msg_res.likely_scam_category

        lower_ocr = out.ocr_text.lower()
        if any(k in lower_ocr for k in ("payment successful", "paid successfully", "transaction id", "utr", "credited", "gpay", "phonepe", "paytm")):
            out.indicators.append({
                "indicator_code": "IMG_PAYMENT_SCREENSHOT_CLAIM",
                "title": "Screenshot Depicts a Payment Confirmation",
                "severity": "info",
                "category": "image_verification_limit",
                "observed_value": "Payment / UTR keywords detected in image text",
                "why_it_matters": "A payment screenshot does NOT prove a real bank transfer occurred; screenshots are easily forged with editing tools or fake apps. Verify directly inside your official bank statement or UPI app.",
                "source_engine": "scamnex_image_rules",
            })

    # Explicit forensic transparency on what screenshots can and cannot prove
    out.limitations.extend([
        "A screenshot alone cannot verify whether a displayed payment transaction actually settled in your bank account.",
        "If this is an email screenshot, SPF, DKIM, and DMARC cryptographic headers cannot be verified without raw email headers.",
        "Visual brand logos inside screenshots can be copied by attackers; verify domain URLs and official helpline numbers independently.",
    ])

    return out
