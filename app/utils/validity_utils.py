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

_VALIDITY_TEXT_PATTERN = re.compile(r"^(\d{1,4})(?:\s*days?.*)?$", re.IGNORECASE)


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
        match = _VALIDITY_TEXT_PATTERN.match(text)
        if not match or int(match.group(1)) <= 0:
            raise ValueError(f"{field_name} must be a positive number of days")
        return int(match.group(1))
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


def calculate_valid_until(form_code: str, data: dict) -> str | None:
    """
    Returns ISO date (YYYY-MM-DD):
    - Quotation from Supplier / to Customer: quotation_date + days
    - All Tender & Bid Forms: opening_date + days
    """
    if not isinstance(data, dict):
        return None
    if form_code not in VALIDITY_FORM_CODES:
        return None

    days = next(
        (
            data.get(k)
            for k in VALIDITY_KEYS
            if isinstance(data.get(k), int)
            and not isinstance(data.get(k), bool)
            and data.get(k) > 0
        ),
        None,
    )
    if not days:
        return None

    base_keys = ("quotation_date",) if form_code in QUOTATION_CODES else OPENING_DATE_KEYS
    for key in base_keys:
        raw = data.get(key)
        if raw in (None, ""):
            continue
        base_date = parse_date_val(raw)
        if base_date is not None:
            return (base_date + timedelta(days=days)).isoformat()
    return None
