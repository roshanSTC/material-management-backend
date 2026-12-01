"""Shared data parsing, normalization, and formatting helpers."""

import re
from datetime import date, datetime
from decimal import Decimal

from app.utils.remark_utils import normalize_remark_for_db

_DATE_FORMATS = ("%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d")
_DECIMAL_PATTERN = re.compile(r"[-+]?(?:\d*\.\d+|\d+)")


def normalize_optional_string(value) -> str | None:
    """Normalize optional string or remark-like structure; return None when empty."""
    if value is None:
        return None
    if isinstance(value, (list, dict)):
        return normalize_remark_for_db(value)
    cleaned = str(value).strip()
    return cleaned if cleaned else None


def normalize_currency(value) -> str | None:
    """Normalize a currency code to stripped uppercase (e.g. 'INR', 'USD', 'EUR')."""
    cleaned = normalize_optional_string(value)
    return cleaned.upper() if cleaned else None


def parse_date_val(val) -> date | None:
    """Parse a date from date, datetime, ISO string, or DD-MM-YYYY / YYYY-MM-DD formats."""
    if val is None:
        return None
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, date):
        return val
    s = str(val).strip()
    if not s:
        return None
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    try:
        if "T" in s:
            return datetime.fromisoformat(s.replace("Z", "+00:00")).date()
        return date.fromisoformat(s[:10])
    except Exception:
        return None


def parse_datetime_val(val) -> datetime | None:
    """Parse a datetime from datetime, date, or ISO string."""
    if val is None:
        return None
    if isinstance(val, datetime):
        return val
    if isinstance(val, date):
        return datetime.combine(val, datetime.min.time())
    s = str(val).strip()
    if not s:
        return None
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def parse_decimal_val(val) -> Decimal | None:
    """Parse a Decimal from numeric values or formatted numeric strings."""
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, Decimal):
        return val
    if isinstance(val, (int, float)):
        return Decimal(str(val))
    s = str(val).strip().replace(",", "")
    if not s:
        return None
    match = _DECIMAL_PATTERN.search(s)
    if not match:
        return None
    return Decimal(match.group(0))


def format_decimal_str(val, places: int = 2) -> str | None:
    """Format a numeric/decimal value as a fixed-precision string."""
    if val is None:
        return None
    try:
        d = Decimal(str(val).strip())
        return f"{d:.{places}f}"
    except Exception:
        return str(val)
