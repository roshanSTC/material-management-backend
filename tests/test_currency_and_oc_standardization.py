"""Tests for standardized currency field, OC item description, and shared utils."""

from datetime import date, datetime
from decimal import Decimal
import json

from app.extensions.database import db
from app.models import (
    BidSubmission,
    CustomerQuotation,
    NotificationAward,
    PurchaseOrder,
    Supplier,
    SupplierOrderConfirmation,
    SupplierOrderConfirmationItem,
    SupplierQuotation,
)
from app.utils.parsing_utils import (
    format_decimal_str,
    normalize_currency,
    normalize_optional_string,
    parse_date_val,
    parse_datetime_val,
    parse_decimal_val,
)
from app.utils.payload_utils import error_response, extract_payload_and_files


def test_parsing_utils_helpers():
    assert normalize_optional_string(None) is None
    assert normalize_optional_string("   ") is None
    assert normalize_optional_string("  hello  ") == "hello"

    assert normalize_currency(None) is None
    assert normalize_currency("  ") is None
    assert normalize_currency(" eur ") == "EUR"
    assert normalize_currency("usd") == "USD"

    assert parse_date_val("25-11-2026") == date(2026, 11, 25)
    assert parse_date_val("2026-11-25") == date(2026, 11, 25)
    assert parse_date_val("2026-11-25T10:30:00Z") == date(2026, 11, 25)
    assert parse_date_val("") is None

    assert parse_datetime_val("2026-11-25T10:30:00") == datetime(2026, 11, 25, 10, 30, 0)
    assert parse_datetime_val(date(2026, 11, 25)) == datetime(2026, 11, 25, 0, 0, 0)
    assert parse_datetime_val("   ") is None

    assert parse_decimal_val("12,345.67") == Decimal("12345.67")
    assert parse_decimal_val("$ 900.50") == Decimal("900.50")
    assert parse_decimal_val(True) is None
    assert format_decimal_str(Decimal("123.4"), places=2) == "123.40"


def test_payload_utils_json_and_multipart(app):
    with app.app_context():
        resp = error_response("SAMPLE_CODE", "Something failed", 422)
        assert resp.status_code == 422
        assert resp.get_json() == {
            "success": False,
            "error": {"code": "SAMPLE_CODE", "message": "Something failed"},
        }

    with app.test_request_context(
        "/test",
        method="POST",
        json={"project_id": 1, "currency": "USD"},
    ):
        payload, files = extract_payload_and_files()
        assert payload == {"project_id": 1, "currency": "USD"}
        assert files == []

    with app.test_request_context(
        "/test",
        method="POST",
        data={"data": json.dumps({"project_id": 2, "currency": "EUR"})},
        content_type="multipart/form-data",
    ):
        payload, files = extract_payload_and_files()
        assert payload == {"project_id": 2, "currency": "EUR"}
        assert files == []


def test_models_expose_currency_only_and_oc_item_description():
    for model in (
        BidSubmission,
        NotificationAward,
        PurchaseOrder,
        CustomerQuotation,
        SupplierQuotation,
        SupplierOrderConfirmation,
    ):
        assert hasattr(model, "currency")
        assert not hasattr(model, "currency_unit")
        assert not hasattr(model, "currency_symbol")

    assert hasattr(SupplierOrderConfirmationItem, "description")


def test_order_confirmation_crud_with_description_and_currency(
    client, access_token, project, app
):
    with app.app_context():
        supplier = Supplier(name="OC Test Supplier")
        db.session.add(supplier)
        db.session.commit()
        supplier_id = supplier.id

    headers = {"Authorization": f"Bearer {access_token}"}
    create_payload = {
        "project_id": project.id,
        "supplier_id": supplier_id,
        "order_confirmation_no": "OC-2026-001",
        "order_confirmation_date": "2026-11-01",
        "currency": "eur",
        "payment_terms": "50% Advance",
        "incoterms": "CIF",
        "delivery_period": "6 Weeks",
        "warranty_period": "12 Months",
        "total_amount": "3000.00",
        "total_net_amount": "3000.00",
        "items": [
            {
                "sr_no": 1,
                "description": "High-Pressure Valve Assembly",
                "hsn_sac": "8481",
                "quantity": 2,
                "unit_price": 1500,
                "total_amount": 3000,
            }
        ],
    }

    create_resp = client.post(
        "/api/v1/order-confirmations",
        json=create_payload,
        headers=headers,
    )
    assert create_resp.status_code == 201, create_resp.get_json()
    created = create_resp.get_json()
    assert created["currency"] == "EUR"
    assert "currency_unit" not in created
    assert "currency_symbol" not in created
    assert len(created["items"]) == 1
    assert created["items"][0]["description"] == "High-Pressure Valve Assembly"

    oc_id = created["id"]

    get_resp = client.get(f"/api/v1/order-confirmations/{oc_id}", headers=headers)
    assert get_resp.status_code == 200
    fetched = get_resp.get_json()
    assert fetched["currency"] == "EUR"
    assert fetched["items"][0]["description"] == "High-Pressure Valve Assembly"

    patch_resp = client.patch(
        f"/api/v1/order-confirmations/{oc_id}",
        json={
            "currency": "usd",
            "items": [
                {
                    "sr_no": 1,
                    "description": "Updated Turbine Valve Assembly",
                    "hsn_sac": "8481",
                    "quantity": 2,
                    "unit_price": 1600,
                    "total_amount": 3200,
                }
            ],
        },
        headers=headers,
    )
    assert patch_resp.status_code == 200, patch_resp.get_json()
    patched = patch_resp.get_json()
    assert patched["currency"] == "USD"
    assert "currency_unit" not in patched
    assert patched["items"][0]["description"] == "Updated Turbine Valve Assembly"

    latest_resp = client.get(
        f"/api/v1/order-confirmations/latest?project_id={project.id}",
        headers=headers,
    )
    assert latest_resp.status_code == 200, latest_resp.get_json()
    latest = latest_resp.get_json()
    assert latest["currency"] == "USD"
    assert "currency_unit" not in latest
    assert latest["items"][0]["description"] == "Updated Turbine Valve Assembly"


def test_supplier_quotation_uses_currency_only(client, access_token, project, app):
    with app.app_context():
        supplier_id = project.supplier_id
        if not supplier_id:
            supplier = Supplier(name="SQ Currency Supplier")
            db.session.add(supplier)
            db.session.flush()
            db_project = db.session.get(type(project), project.id)
            db_project.supplier_id = supplier.id
            db.session.commit()
            supplier_id = supplier.id

    headers = {"Authorization": f"Bearer {access_token}"}
    resp = client.post(
        "/api/v1/supplier-quotations",
        json={
            "project_id": project.id,
            "supplier_id": supplier_id,
            "quotation_no": "SQ-CUR-100",
            "quotation_date": "2026-11-10",
            "currency": "eur",
            "quotation_value": "5000.00",
            "items": [
                {
                    "description": "Rotor Bearing",
                    "hsn_sac": "8482",
                    "quantity": 5,
                    "unit_price": 1000,
                    "total_amount": 5000,
                }
            ],
        },
        headers=headers,
    )
    assert resp.status_code == 201, resp.get_json()
    data = resp.get_json()
    sq = data.get("supplier_quotation", data)
    assert sq["currency"] == "EUR"
    assert "currency_unit" not in sq
    assert "currency_symbol" not in sq
