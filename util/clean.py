import re
import unicodedata

try:
    from unidecode import unidecode
except ImportError:
    unidecode = None


# Money amounts: e.g., $1,250.00, USD 500, €250.50, 10k
AMOUNT_RE = re.compile(
    r"(?:(?:US\$|CA\$|AU\$|[$€£¥])\s?\d[\d,]*(?:\.\d{1,2})?(?:\s?(?:thousand|million|billion|k|m|b))?"
    r"|\b\d[\d,]*(?:\.\d{1,2})?\s?(?:USD|EUR|GBP|CAD|AUD|dollars?|euros?|pounds?)\b)",
    re.IGNORECASE,
)

# Deadlines / durations: e.g., within 30 calendar days, 14 business days, 60 days
DEADLINE_RE = re.compile(
    r"\b(?:within\s+|no\s+later\s+than\s+|up\s+to\s+)?\d+\s+(?:calendar\s+|business\s+)?(?:days?|weeks?|months?|years?|hours?)\b",
    re.IGNORECASE,
)

# Dates: ISO, slash/dash numeric, and Month DD, YYYY
DATE_RE = re.compile(
    r"\b(?:\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4}"
    r"|(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{2,4})?)\b",
    re.IGNORECASE,
)

# Company / entity names: capitalized multi-word names ending in corporate suffixes
COMPANY_RE = re.compile(
    r"\b(?:[A-Z][A-Za-z0-9&'.-]*\s+){0,5}[A-Z][A-Za-z0-9&'.-]*\s+"
    r"(?:Inc\.?|LLC\.?|L\.L\.C\.?|Ltd\.?|Corp\.?|Corporation|Company|Co\.?|LP|LLP|PLC|GmbH)\b"
)

# Standalone numbers / percentages / section identifiers
NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)?%?\b")
PUNCT_RE = re.compile(r"[^\w\s\[\]]+")
WHITESPACE_RE = re.compile(r"\s+")


def clean_text(text: str) -> str:
    """Clean formatting/unicode and normalize amounts, deadlines, dates, companies, and numbers."""
    if not text:
        return ""

    # Normalize unicode compatibility forms and strip non-ASCII accents/symbols
    text = unicodedata.normalize("NFKC", text)
    if unidecode is not None:
        text = unidecode(text)
    else:
        text = text.encode("ascii", "ignore").decode("ascii")

    # Normalize line breaks and remove excessive horizontal dashes/underscores/bullets
    text = re.sub(r"[-_=*~]{3,}", " ", text)
    text = re.sub(r"[•▪◦▪❖➢➔►]+", " ", text)

    # Replace domain entities before stripping punctuation
    text = AMOUNT_RE.sub(" [AMOUNT] ", text)
    text = DEADLINE_RE.sub(" [DEADLINE] ", text)
    text = DATE_RE.sub(" [DATE] ", text)
    text = COMPANY_RE.sub(" [IDENTIFIER] ", text)
    text = NUMBER_RE.sub(" [NUMBER] ", text)

    # Remove remaining punctuation while preserving [TAG] brackets and underscores
    text = PUNCT_RE.sub(" ", text)
    text = text.lower()

    # Restore normalized tags cleanly in lowercase or uppercase token form
    text = re.sub(r"\[\s*amount\s*\]", "[AMOUNT]", text)
    text = re.sub(r"\[\s*deadline\s*\]", "[DEADLINE]", text)
    text = re.sub(r"\[\s*date\s*\]", "[DATE]", text)
    text = re.sub(r"\[\s*identifier\s*\]", "[IDENTIFIER]", text)
    text = re.sub(r"\[\s*number\s*\]", "[NUMBER]", text)

    # Collapse repeated adjacent identical tags (e.g., [IDENTIFIER] [IDENTIFIER])
    text = re.sub(r"(\[(?:AMOUNT|DEADLINE|DATE|IDENTIFIER|NUMBER)\])(?:\s+\1)+", r"\1", text)

    return WHITESPACE_RE.sub(" ", text).strip()


if __name__ == "__main__":
    raw = "Acme Corp., LLC requires $1,500.00 within 15 business days by Jan 12, 2027 — no refunds!"
    print(clean_text(raw))