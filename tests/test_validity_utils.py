from datetime import date, datetime
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.models.project_step import ProjectStep
from app.utils.validity_utils import (
    BID_CODES,
    BID_TO_TENDER_CODE,
    OPENING_DATE_KEYS,
    QUOTATION_CODES,
    TENDER_CODES,
    VALIDITY_KEYS,
    calculate_valid_until,
    normalize_validity_days,
    parse_validity_days,
)


class TestNormalizeValidityDays:
    @pytest.mark.parametrize("key", VALIDITY_KEYS)
    @pytest.mark.parametrize(
        "raw,expected",
        [
            (30, 30),
            (60, 60),
            (90, 90),
            (1, 1),
            (30.0, 30),
            (60.4, 60),
            ("90", 90),
            ("30 days", 30),
            ("90 days", 90),
            ("30 Days from opening", 30),
            ("  60  day  ", 60),
            ("45days", 45),
            ("30d", 30),
            ("4 weeks", 28),
            ("90 WEEKS", 630),
            ("1 week", 7),
            ("2 months", 60),
            ("3 MONTHS", 90),
            ("1 month", 30),
        ],
    )
    def test_valid_values_normalized_to_positive_int(self, key, raw, expected):
        data = {key: raw, "other": "unchanged"}
        result = normalize_validity_days(data)
        assert result[key] == expected
        assert type(result[key]) is int
        assert result["other"] == "unchanged"

    @pytest.mark.parametrize("key", VALIDITY_KEYS)
    @pytest.mark.parametrize("empty", [None, ""])
    def test_empty_values_unchanged(self, key, empty):
        data = {key: empty}
        result = normalize_validity_days(data)
        assert result[key] == empty

    @pytest.mark.parametrize("key", VALIDITY_KEYS)
    @pytest.mark.parametrize(
        "invalid",
        [
            0,
            -30,
            0.0,
            -1.5,
            float("inf"),
            float("nan"),
            True,
            False,
            "0",
            "0 days",
            "-10 days",
            "abc",
            "days 30",
            "2026-09-02",
            "02/09/2026",
            "2026/09/02",
            "12345",
        ],
    )
    def test_invalid_values_raise_value_error(self, key, invalid):
        with pytest.raises(ValueError, match=f"{key} must be a positive number of days"):
            normalize_validity_days({key: invalid})

    def test_whitespace_only_string_becomes_none(self):
        assert parse_validity_days("   ") is None
        data = {"quotation_validity": "   "}
        normalize_validity_days(data)
        assert data["quotation_validity"] is None

    def test_multiple_keys_in_one_payload(self):
        data = {
            "quotation_validity": "30 days",
            "tender_validity": 60,
            "bid_validity": "90 Days from opening",
            "validity": "120",
        }
        normalize_validity_days(data)
        assert data == {
            "quotation_validity": 30,
            "tender_validity": 60,
            "bid_validity": 90,
            "validity": 120,
        }


class TestCalculateValidUntil:
    @pytest.mark.parametrize("form_code", sorted(QUOTATION_CODES))
    @pytest.mark.parametrize(
        "raw_date,days,expected",
        [
            ("2026-01-01", 30, "2026-01-31"),
            ("2026-01-01T10:30:00Z", 60, "2026-03-02"),
            ("01-01-2026", 90, "2026-04-01"),
            (date(2026, 6, 15), 30, "2026-07-15"),
            (datetime(2026, 6, 15, 14, 0), 60, "2026-08-14"),
        ],
    )
    def test_quotation_forms_use_quotation_date(self, form_code, raw_date, days, expected):
        data = {
            "quotation_date": raw_date,
            "quotation_validity": days,
            "opening_date_time": "2020-01-01",  # must be ignored for quotations
        }
        assert calculate_valid_until(form_code, data) == expected

    @pytest.mark.parametrize("form_code", sorted(TENDER_CODES | BID_CODES))
    @pytest.mark.parametrize("opening_key", OPENING_DATE_KEYS)
    def test_tender_and_bid_forms_use_opening_date(self, form_code, opening_key):
        data = {
            opening_key: "2026-03-10T11:00:00Z",
            "quotation_date": "2020-01-01",  # must be ignored for tenders/bids
            "bid_validity" if form_code in BID_CODES else "tender_validity": 90,
        }
        assert calculate_valid_until(form_code, data) == "2026-06-08"

    def test_returns_none_for_non_validity_form_codes(self):
        assert (
            calculate_valid_until(
                "FORM_32_EWAY_BILL",
                {"quotation_date": "2026-01-01", "validity": 30},
            )
            is None
        )
        assert (
            calculate_valid_until(
                "FORM_14_PURCHASE_ORDER",
                {"opening_date_time": "2026-01-01", "validity": 30},
            )
            is None
        )

    def test_returns_none_when_validity_not_positive_int_or_missing_date(self):
        assert (
            calculate_valid_until(
                "FORM_11_SUPPLIER_QUOTATION",
                {"quotation_date": "2026-01-01", "quotation_validity": "not-valid"},
            )
            is None
        )
        assert (
            calculate_valid_until(
                "FORM_11_SUPPLIER_QUOTATION",
                {"quotation_date": "2026-01-01", "quotation_validity": True},
            )
            is None
        )
        assert (
            calculate_valid_until(
                "FORM_11_SUPPLIER_QUOTATION",
                {"quotation_validity": 30},
            )
            is None
        )
        assert (
            calculate_valid_until(
                "FORM_04_LTE",
                {"bid_opening_date_time": "not-a-date", "tender_validity": 60},
            )
            is None
        )

    def test_string_validity_from_dedicated_tables_calculates_valid_until(self):
        assert (
            calculate_valid_until(
                "FORM_11_SUPPLIER_QUOTATION",
                {"quotation_date": "2026-01-01", "quotation_validity": "2 months"},
            )
            == "2026-03-02"
        )
        assert (
            calculate_valid_until(
                "FORM_04_LTE",
                {"bid_opening_date_time": "2026-01-01", "tender_validity": "4 weeks"},
            )
            == "2026-01-29"
        )

    @pytest.mark.parametrize("bid_code,tender_code", sorted(BID_TO_TENDER_CODE.items()))
    def test_bid_forms_fall_back_to_parent_tender_opening_date(self, bid_code, tender_code):
        assert tender_code in TENDER_CODES
        result = calculate_valid_until(
            bid_code,
            {"bid_validity": 60},
            fallback_data={"bid_opening_date_time": "2025-10-07T15:00:00"},
        )
        assert result == "2025-12-06"


class TestProjectStepSerialization:
    def test_quotation_step_to_dict_includes_valid_until(self):
        step = ProjectStep(
            id=1,
            project_id=10,
            step_order=1,
            step_number=1,
            form_code="FORM_11_SUPPLIER_QUOTATION",
            step_name="Quotation from Supplier",
            status="in_progress",
            progress_percentage=50,
            data={"quotation_date": "2026-09-01", "quotation_validity": 60},
        )
        step.form_definition = SimpleNamespace(category="Sourcing & Quotations", icon="pi pi-tags", name="Quotation from Supplier", description="")
        payload = step.to_dict(include_data=True)
        assert payload["valid_until"] == "2026-10-31"
        assert payload["data"]["quotation_validity"] == 60

    def test_tender_step_to_dict_includes_valid_until(self):
        step = ProjectStep(
            id=2,
            project_id=10,
            step_order=2,
            step_number=2,
            form_code="FORM_04_LTE",
            step_name="Limited Tender Enquiry (LTE)",
            status="in_progress",
            progress_percentage=50,
            data={"bid_opening_date_time": "2026-05-01T09:30:00Z", "tender_validity": 90},
        )
        step.form_definition = SimpleNamespace(category="Pre-Bidding & Tenders", icon="pi pi-briefcase", name="Limited Tender Enquiry (LTE)", description="")
        payload = step.to_dict(include_data=True)
        assert payload["valid_until"] == "2026-07-30"

    def test_eway_bill_preserves_explicit_valid_until(self):
        step = ProjectStep(
            id=3,
            project_id=10,
            step_order=3,
            step_number=3,
            form_code="FORM_32_EWAY_BILL",
            step_name="E-Way Bill",
            status="completed",
            progress_percentage=100,
            data={"valid_until": "2026-12-31"},
        )
        step.form_definition = SimpleNamespace(category="Logistics & Customs", icon="pi pi-truck", name="E-Way Bill", description="")
        payload = step.to_dict(include_data=True)
        assert payload["valid_until"] == "2026-12-31"


class TestMigrationModule:
    def test_migration_metadata_and_sql_guards(self):
        mig_path = (
            Path(__file__).resolve().parent.parent
            / "migrations"
            / "versions"
            / "20261222_normalize_validity_days.py"
        )
        spec = importlib.util.spec_from_file_location("validity_migration", mig_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        assert mod.revision == "20261222_validity_days"
        assert mod.down_revision == "20261221_clarifications"
        assert callable(mod.upgrade)
        assert callable(mod.downgrade)

        source = mig_path.read_text(encoding="utf-8")
        for key in VALIDITY_KEYS:
            assert f"'{key}'" in source
        assert "jsonb_typeof" in source
        assert "postgresql" in source
        assert "~*" in source
        assert "\\b" not in source
        assert "* 7" in source
        assert "* 30" in source
        assert "weeks?" in source
        assert "months?" in source
        assert len(mod.DEDICATED_VALIDITY_COLUMNS) == 13
        for table_name, col_name in mod.DEDICATED_VALIDITY_COLUMNS:
            assert table_name in source
            assert col_name in source
