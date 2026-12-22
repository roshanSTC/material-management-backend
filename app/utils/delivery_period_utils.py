"""Delivery-period (weeks) normalization helper (Spec Section 10)."""

import math
import re

DELIVERY_PERIOD_FORM_CODES = frozenset({
    "FORM_11_SUPPLIER_QUOTATION",
    "FORM_13_PAC_TENDER",
    "FORM_15_BID_DOCUMENT",
    "FORM_16_ORDER_CONFIRMATION",
    "FORM_17_PROFORMA_INVOICE",
    "FORM_18_SUPPLIER_INVOICE",
    "FORM_29_BID_DOC_TECHNO_COMMERCIAL",
    "FORM_31_BID_DOC_LTE",
    "FORM_34_BID_DOC_STE",
    "FORM_36_BID_DOC_ICB",
    "FORM_38_BID_DOC_GTE",
    "FORM_41_BID_DOC_E_TENDER",
})

_WEEKS_PATTERN = re.compile(r"^(\d{1,4})(?:\s*weeks?.*)?$", re.IGNORECASE)


def parse_delivery_period_weeks(val) -> int | None:
    """Parse and validate a delivery_period value as a positive integer number of weeks."""
    if val in (None, ""):
        return None
    if isinstance(val, bool):
        raise ValueError("delivery_period must be a positive number of weeks")
    if isinstance(val, (int, float)):
        if isinstance(val, float) and not math.isfinite(val):
            raise ValueError("delivery_period must be a positive number of weeks")
        rounded = int(round(val))
        if val <= 0 or rounded <= 0:
            raise ValueError("delivery_period must be a positive number of weeks")
        return rounded
    if isinstance(val, str):
        text = val.strip()
        if not text:
            return None
        match = _WEEKS_PATTERN.match(text)
        if not match or int(match.group(1)) <= 0:
            raise ValueError("delivery_period must be a positive number of weeks")
        return int(match.group(1))
    raise ValueError("delivery_period must be a positive number of weeks")


def normalize_delivery_period_weeks(data: dict) -> dict:
    """Ensure delivery_period is stored as a positive integer (weeks)."""
    if not isinstance(data, dict) or "delivery_period" not in data:
        return data
    val = data.get("delivery_period")
    if val in (None, ""):
        return data
    data["delivery_period"] = parse_delivery_period_weeks(val)
    return data
