"""Validity-days normalization and expiry date calculation helpers (Spec Section 9)."""

import math
import re
from datetime import timedelta

from app.utils.parsing_utils import parse_date_val

QUOTATION_CODES = frozenset({
    "FORM_11_SUPPLIER_QUOTATION",
    "FORM_12_CUSTOMER_QUOTATION",
})

TENDER_CODES = frozenset({
    "FORM_01_PQB",
    "FORM_04_LTE",
    "FORM_07_EOI",
    "FORM_13_PAC_TENDER",
    "FORM_30_TECHNO_COMMERCIAL_TENDER",
    "FORM_33_STE",
    "FORM_35_ICB",
    "FORM_37_GTE",
    "FORM_40_E_TENDER",
})

BID_CODES = frozenset({
    "FORM_02_PQB_BID_DOCUMENT",
    "FORM_15_BID_DOCUMENT",
    "FORM_29_BID_DOC_TECHNO_COMMERCIAL",
    "FORM_31_BID_DOC_LTE",
    "FORM_34_BID_DOC_STE",
    "FORM_36_BID_DOC_ICB",
    "FORM_38_BID_DOC_GTE",
    "FORM_39_BID_DOC_EOI",
    "FORM_41_BID_DOC_E_TENDER",
})

# Maps each Bid Document form code to its parent Tender form code for opening-date fallback.
BID_TO_TENDER_CODE: dict[str, str] = {
    "FORM_02_PQB_BID_DOCUMENT": "FORM_01_PQB",
    "FORM_31_BID_DOC_LTE": "FORM_04_LTE",
    "FORM_34_BID_DOC_STE": "FORM_33_STE",
    "FORM_36_BID_DOC_ICB": "FORM_35_ICB",
    "FORM_38_BID_DOC_GTE": "FORM_37_GTE",
    "FORM_39_BID_DOC_EOI": "FORM_07_EOI",
    "FORM_29_BID_DOC_TECHNO_COMMERCIAL": "FORM_30_TECHNO_COMMERCIAL_TENDER",
    "FORM_41_BID_DOC_E_TENDER": "FORM_40_E_TENDER",
    "FORM_15_BID_DOCUMENT": "FORM_13_PAC_TENDER",
}

VALIDITY_FORM_CODES = QUOTATION_CODES | TENDER_CODES | BID_CODES

OPENING_DATE_KEYS = (
    "pqb_opening_date_time",
    "eoi_opening_date_time",
    "bid_opening_date_time",
    "opening_date_time",
)

VALIDITY_KEYS = (
    "quotation_validity",
    "tender_validity",
    "bid_validity",
    "validity",
)

_DAYS_PATTERN = re.compile(r"^(\d{1,4})(?:\s*(?:days?|d\b).*)?$", re.IGNORECASE)
_WEEKS_PATTERN = re.compile(r"^(\d{1,4})\s*weeks?\b.*$", re.IGNORECASE)
_MONTHS_PATTERN = re.compile(r"^(\d{1,4})\s*months?\b.*$", re.IGNORECASE)


def parse_validity_days(val, field_name: str = "validity") -> int | None:
    """Parse and validate a single validity value as a positive integer number of days."""
    if val in (None, ""):
        return None
    if isinstance(val, bool):
        raise ValueError(f"{field_name} must be a positive number of days")
    if isinstance(val, (int, float)):
        if isinstance(val, float) and not math.isfinite(val):
            raise ValueError(f"{field_name} must be a positive number of days")
        rounded = int(round(val))
        if val <= 0 or rounded <= 0:
            raise ValueError(f"{field_name} must be a positive number of days")
        return rounded
    if isinstance(val, str):
        text = val.strip()
        if not text:
            return None
        match = _DAYS_PATTERN.match(text)
        if match:
            n = int(match.group(1))
            if n <= 0:
                raise ValueError(f"{field_name} must be a positive number of days")
            return n
        match = _WEEKS_PATTERN.match(text)
        if match:
            n = int(match.group(1))
            if n <= 0:
                raise ValueError(f"{field_name} must be a positive number of days")
            return n * 7
        match = _MONTHS_PATTERN.match(text)
        if match:
            n = int(match.group(1))
            if n <= 0:
                raise ValueError(f"{field_name} must be a positive number of days")
            return n * 30
        raise ValueError(f"{field_name} must be a positive number of days")
    raise ValueError(f"{field_name} must be a positive number of days")


def normalize_validity_days(data: dict) -> dict:
    """Ensure validity fields in a payload dict are stored as positive integers (days)."""
    if not isinstance(data, dict):
        return data
    for key in VALIDITY_KEYS:
        if key not in data:
            continue
        val = data.get(key)
        if val in (None, ""):
            continue
        data[key] = parse_validity_days(val, field_name=key)
    return data


def _find_first_date(source: dict | None, keys: tuple[str, ...]):
    if not isinstance(source, dict):
        return None
    for key in keys:
        raw = source.get(key)
        if raw in (None, ""):
            continue
        parsed = parse_date_val(raw)
        if parsed is not None:
            return parsed
    return None


def _find_first_validity_days(data: dict) -> int | None:
    for key in VALIDITY_KEYS:
        raw = data.get(key)
        if raw in (None, ""):
            continue
        try:
            days = parse_validity_days(raw, field_name=key)
        except ValueError:
            continue
        if days is not None and days > 0:
            return days
    return None


def calculate_valid_until(
    form_code: str,
    data: dict,
    fallback_data: dict | None = None,
) -> str | None:
    """
    Returns ISO date (YYYY-MM-DD):
    - Quotation from Supplier / to Customer: quotation_date + days
    - All Tender & Bid Forms: opening_date + days
      (for Bid Forms without their own opening date, falls back to `fallback_data`
      from the matching parent Tender step)
    """
    if not isinstance(data, dict):
        return None
    if form_code not in VALIDITY_FORM_CODES:
        return None

    days = _find_first_validity_days(data)
    if not days:
        return None

    if form_code in QUOTATION_CODES:
        base_date = _find_first_date(data, ("quotation_date",))
    else:
        base_date = _find_first_date(data, OPENING_DATE_KEYS)
        if base_date is None and form_code in BID_CODES and fallback_data is not None:
            base_date = _find_first_date(fallback_data, OPENING_DATE_KEYS)

    if base_date is None:
        return None

    return (base_date + timedelta(days=days)).isoformat()
