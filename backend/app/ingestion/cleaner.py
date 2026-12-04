import re
from typing import Optional

EMAIL_REGEX = re.compile(r"^[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}$")

ADDRESS_ABBREVIATIONS = {
    r"\brd\.?(?=\s|$)": "Road",
    r"\bst\.?(?=\s|$)": "Street",
    r"\bave\.?(?=\s|$)": "Avenue",
    r"\bblvd\.?(?=\s|$)": "Boulevard",
    r"\bm\.?\s*g\.?\s*road\b": "MG Road",
    r"\bf\.?\s*c\.?\s*road\b": "FC Road",
}


def clean_name(name: Optional[str]) -> Optional[str]:
    if not name:
        return None
    normalized = " ".join(str(name).strip().split())
    if not normalized:
        return None
    return normalized.title()


def clean_email(email: Optional[str]) -> tuple[Optional[str], bool]:
    if not email:
        return None, False
    cleaned = str(email).strip().lower()
    if not cleaned:
        return None, False
    is_valid = bool(EMAIL_REGEX.match(cleaned))
    return cleaned, is_valid


def clean_phone(phone: Optional[str]) -> tuple[Optional[str], bool]:
    if not phone:
        return None, False
    digits = re.sub(r"\D", "", str(phone))
    if not digits:
        return None, False
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    is_valid = len(digits) == 10 and digits[0] in "6789"
    return digits, is_valid


def clean_address(address: Optional[str]) -> Optional[str]:
    if not address:
        return None
    text = " ".join(str(address).strip().split())
    if not text:
        return None
    for pattern, replacement in ADDRESS_ABBREVIATIONS.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    return " ".join(text.split())
