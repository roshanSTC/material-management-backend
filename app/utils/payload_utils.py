"""Shared HTTP request payload extraction, error response, and entity resolution helpers."""

import json

from flask import current_app, jsonify, make_response, request
from marshmallow import ValidationError

from app.extensions.database import db
from app.services.storage.factory import get_storage


def error_response(code: str, message, status: int = 400):
    """Build a standard JSON error response envelope."""
    return make_response(
        jsonify({"success": False, "error": {"code": code, "message": message}}),
        status,
    )


def extract_payload_and_files(
    *,
    file_keys: tuple[str, ...] = ("file", "files", "attachments"),
    include_all_files: bool = False,
) -> tuple[dict, list]:
    """Extract JSON/multipart payload dict and uploaded files from the current Flask request."""
    files: list = []
    if request.files:
        seen_keys: set[str] = set()
        for key in file_keys:
            if key in request.files:
                seen_keys.add(key)
                files.extend(
                    f for f in request.files.getlist(key) if f and getattr(f, "filename", None)
                )
        if include_all_files or not files:
            for key in request.files:
                if key not in seen_keys:
                    files.extend(
                        f for f in request.files.getlist(key) if f and getattr(f, "filename", None)
                    )

    content_type = request.content_type or ""
    if "multipart/form-data" in content_type or not request.is_json:
        data_raw = request.form.get("data")
        if data_raw:
            try:
                raw_payload = json.loads(data_raw)
            except (json.JSONDecodeError, TypeError) as exc:
                raise ValidationError(f"Invalid JSON in form data: {exc}")
        elif request.is_json:
            raw_payload = request.get_json(silent=True) or {}
        else:
            raw_payload = request.get_json(silent=True) or request.form.to_dict() or {}
    else:
        raw_payload = request.get_json(silent=True) or {}

    if isinstance(raw_payload, dict) and "data" in raw_payload:
        inner = raw_payload["data"]
        if isinstance(inner, str):
            try:
                raw_payload = json.loads(inner)
            except Exception:
                pass
        elif isinstance(inner, dict) and len(raw_payload) == 1:
            raw_payload = inner

    return raw_payload, files


def resolve_project_customer(payload: dict, *, create_default: bool = True) -> None:
    """Auto-resolve customer_id from project or customer_name when omitted in payload."""
    if not isinstance(payload, dict):
        return
    pid = payload.get("project_id")
    if not pid:
        return
    try:
        pid_int = int(pid)
        from app.models import Customer, Project

        project = db.session.get(Project, pid_int)
        if not project:
            return
        if not payload.get("customer_id"):
            if project.customer_id:
                payload["customer_id"] = project.customer_id
            elif create_default or payload.get("customer_name"):
                c_name = str(payload.get("customer_name") or "Default Customer").strip()
                cust = db.session.execute(
                    db.select(Customer).where(Customer.name.ilike(c_name))
                ).scalars().first()
                if not cust:
                    cust = Customer(name=c_name)
                    db.session.add(cust)
                    db.session.flush()
                payload["customer_id"] = cust.id
                project.customer_id = cust.id
                db.session.flush()
        elif not project.customer_id:
            project.customer_id = int(payload["customer_id"])
            db.session.flush()
    except Exception:
        pass


def resolve_project_supplier(payload: dict, *, create_default: bool = False) -> None:
    """Auto-resolve supplier_id from project or supplier_name when omitted in payload."""
    if not isinstance(payload, dict):
        return
    pid = payload.get("project_id") or payload.get("projectId")
    if not pid:
        return
    try:
        pid_int = int(pid)
        from app.models import Project, Supplier

        project = db.session.get(Project, pid_int)
        if not project:
            return
        sid = payload.get("supplier_id") or payload.get("supplierId")
        if not sid:
            if project.supplier_id:
                payload["supplier_id"] = project.supplier_id
            elif create_default or payload.get("supplier_name"):
                s_name = str(payload.get("supplier_name") or "Default Supplier").strip()
                sup = db.session.execute(
                    db.select(Supplier).where(Supplier.name.ilike(s_name))
                ).scalars().first()
                if not sup:
                    sup = Supplier(name=s_name)
                    db.session.add(sup)
                    db.session.flush()
                payload["supplier_id"] = sup.id
                project.supplier_id = sup.id
                db.session.flush()
        elif not project.supplier_id:
            project.supplier_id = int(sid)
            db.session.flush()
    except Exception:
        pass


def cleanup_uploaded_files(storage_keys: list[str]) -> None:
    """Best-effort delete of stored attachment files."""
    storage = get_storage()
    for storage_key in storage_keys:
        try:
            if storage.exists(storage_key):
                storage.delete(storage_key)
        except Exception:
            current_app.logger.exception(
                "Failed to cleanup attachment: %s", storage_key
            )
