from datetime import datetime

from flask import current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_smorest import Blueprint
from marshmallow import ValidationError

from app.extensions.database import db
from app.utils.payload_utils import (
    error_response as _error,
    extract_payload_and_files as _base_extract_payload_and_files,
)
from app.models import (
    ConsultancyInvoice,
    Corrigendum,
    CorrigendumItem,
    ExpressionOfInterest,
    ExpressionOfInterestItem,
    LimitedTenderEnquiry,
    LimitedTenderEnquiryItem,
    NotificationAward,
    NotificationAwardItem,
    PqbBidDocument,
    PqbBidDocumentItem,
    PreQualificationBid,
    PreQualificationBidItem,
    Project,
    ProjectStep,
)
from app.schemas.phase1 import (
    ConsultancyInvoiceCreateSchema,
    ConsultancyInvoiceUpdateSchema,
    CorrigendumCreateSchema,
    CorrigendumUpdateSchema,
    ExpressionOfInterestCreateSchema,
    ExpressionOfInterestUpdateSchema,
    LatestCorrigendumQuerySchema,
    LatestCorrigendumResponseSchema,
    LatestExpressionOfInterestQuerySchema,
    LatestExpressionOfInterestResponseSchema,
    LatestLimitedTenderEnquiryQuerySchema,
    LatestLimitedTenderEnquiryResponseSchema,
    LatestPqbBidDocumentQuerySchema,
    LatestPqbBidDocumentResponseSchema,
    LatestPreQualificationBidQuerySchema,
    LatestPreQualificationBidResponseSchema,
    LimitedTenderEnquiryCreateSchema,
    LimitedTenderEnquiryUpdateSchema,
    NotificationAwardCreateSchema,
    NotificationAwardUpdateSchema,
    PqbBidDocumentCreateSchema,
    PqbBidDocumentUpdateSchema,
    PreQualificationBidCreateSchema,
    PreQualificationBidUpdateSchema,
)
from app.services.attachment_service import (
    create_attachment,
    delete_attachment,
    list_attachments,
)
from app.utils.remark_utils import get_step_remarks_for_response

# =========================================================================
# BLUEPRINTS DEFINITIONS
# =========================================================================
pre_qualification_bid_bp = Blueprint(
    "pre_qualification_bids",
    __name__,
    url_prefix="/api/v1/pre-qualification-bids",
    description="Pre-Qualification Bids APIs",
)

pre_qualification_bid_singular_bp = Blueprint(
    "pre_qualification_bid_singular",
    __name__,
    url_prefix="/api/v1/pre-qualification-bid",
    description="Pre-Qualification Bid Singular APIs",
)


pqb_bid_document_bp = Blueprint(
    "pqb_bid_documents",
    __name__,
    url_prefix="/api/v1/pqb-bid-documents",
    description="PQB Bid Documents APIs",
)

pqb_bid_document_singular_bp = Blueprint(
    "pqb_bid_document_singular",
    __name__,
    url_prefix="/api/v1/pqb-bid-document",
    description="PQB Bid Document Singular APIs",
)

corrigendum_bp = Blueprint(
    "corrigendums",
    __name__,
    url_prefix="/api/v1/corrigendums",
    description="Corrigendums APIs",
)

limited_tender_enquiry_bp = Blueprint(
    "limited_tender_enquiries",
    __name__,
    url_prefix="/api/v1/limited-tender-enquiries",
    description="Limited Tender Enquiries APIs",
)

notification_award_bp = Blueprint(
    "notification_awards",
    __name__,
    url_prefix="/api/v1/notification-awards",
    description="Notification Awards APIs",
)

consultancy_invoice_bp = Blueprint(
    "consultancy_invoices",
    __name__,
    url_prefix="/api/v1/consultancy-invoices",
    description="Consultancy Invoices APIs",
)

expression_of_interest_bp = Blueprint(
    "expressions_of_interest",
    __name__,
    url_prefix="/api/v1/expressions-of-interest",
    description="Expressions of Interest APIs",
)



PHASE1_BLUEPRINTS = [
    pre_qualification_bid_bp,
    pre_qualification_bid_singular_bp,
    pqb_bid_document_bp,
    pqb_bid_document_singular_bp,
    corrigendum_bp,
    limited_tender_enquiry_bp,
    notification_award_bp,
    consultancy_invoice_bp,
    expression_of_interest_bp,
]


# =========================================================================
# HELPER FUNCTIONS
# =========================================================================
def _extract_payload_and_files():
    return _base_extract_payload_and_files(
        file_keys=("file", "files", "attachments", "upload_bid_document", "upload_tender_document"),
        include_all_files=True,
    )


def _get_user_id():
    try:
        return int(get_jwt_identity())
    except (TypeError, ValueError):
        return 1


def _save_attachments(files, entity_type: str, entity_id: int, user_id: int):
    for f in files:
        if not f or not getattr(f, "filename", None):
            continue
        try:
            create_attachment(
                file=f,
                entity_type=entity_type,
                entity_id=entity_id,
                uploaded_by=user_id,
            )
        except Exception as e:
            current_app.logger.warning(f"Error saving attachment: {e}")


def _save_remarks(project_id: int, step_number: int, entity_id: int, remarks_data, user_id: int):
    if not remarks_data:
        return
    from app.services.step_remark_service import sync_step_remarks
    if isinstance(remarks_data, str) and remarks_data.strip():
        remarks_list = [{"remark": remarks_data.strip(), "user_id": user_id}]
    elif isinstance(remarks_data, list):
        remarks_list = remarks_data
    else:
        remarks_list = []
    if remarks_list:
        try:
            sync_step_remarks(
                project_id=project_id,
                step_number=step_number,
                remarks_data=remarks_list,
                default_user_id=user_id,
                entity_id=entity_id,
            )
        except Exception as e:
            current_app.logger.warning(f"Error syncing remarks for step {step_number}: {e}")


def _serialize_attachments(entity_type: str, entity_id: int):
    atts = list_attachments(entity_type=entity_type, entity_id=entity_id)
    return [
        {
            "id": a.id,
            "entity_type": a.entity_type,
            "entity_id": a.entity_id,
            "upload_key": getattr(a, "upload_key", None),
            "file_name": a.file_name,
            "filename": a.file_name,
            "content_type": a.content_type,
            "file_size": a.to_dict()["file_size"] if hasattr(a, "to_dict") else a.file_size,
            "file_size_bytes": a.file_size,
            "storage_key": a.storage_key,
            "download_url": f"/api/v1/attachments/{a.id}/download",
            "preview_url": f"/api/v1/attachments/{a.id}/preview",
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in atts
    ]


# =========================================================================
# 1. PRE-QUALIFICATION BID (FORM_01_PQB)
# =========================================================================
def _serialize_pqb(rec):
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "pqb_title": rec.pqb_title,
        "pqb_no": rec.pqb_no,
        "bid_number": rec.pqb_no,
        "pqb_issuing_date": rec.pqb_issuing_date.isoformat() if rec.pqb_issuing_date else None,
        "pqb_closing_date_time": rec.pqb_closing_date_time.isoformat() if rec.pqb_closing_date_time else None,
        "pqb_opening_date_time": rec.pqb_opening_date_time.isoformat() if rec.pqb_opening_date_time else None,
        "mode_of_bid_submission": rec.mode_of_bid_submission,
        "supply_location": rec.supply_location,
        "remark": rec.remark,
        "remarks": get_step_remarks_for_response(rec.project_id, 1, fallback_raw=rec.remark, entity_id=rec.id),
        "items": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "unit": it.unit,
                "quantity": float(it.quantity) if it.quantity is not None else None,
            }
            for it in (rec.items or [])
        ],
        "attachments": _serialize_attachments("pre_qualification_bid", rec.id),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


@pre_qualification_bid_bp.get("")
@pre_qualification_bid_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def list_pqbs():
    project_id = request.args.get("project_id", type=int)
    query = PreQualificationBid.query
    if project_id:
        query = query.filter_by(project_id=project_id)
    records = query.order_by(PreQualificationBid.id.desc()).all()
    return jsonify([_serialize_pqb(r) for r in records]), 200


def _handle_get_latest_pqb(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    query = PreQualificationBid.query
    if project_id is not None:
        try:
            pid = int(project_id)
            if pid <= 0:
                return _error("INVALID_PROJECT_ID", "project_id must be a positive integer.", 400)
        except (ValueError, TypeError):
            return _error("INVALID_PROJECT_ID", "project_id must be an integer.", 400)

        project = db.session.get(Project, pid)
        if not project:
            return _error("PROJECT_NOT_FOUND", f"Project {pid} not found.", 404)
        query = query.filter_by(project_id=pid)

    rec = query.order_by(PreQualificationBid.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Pre-qualification bid not found.", 404)

    serialized = _serialize_pqb(rec)
    return jsonify({
        "pqb_no": rec.pqb_no,
        "items": serialized.get("items", []),
    }), 200


@pre_qualification_bid_bp.get("/latest")
@pre_qualification_bid_bp.doc(
    security=[{"BearerAuth": []}],
    summary="Get Latest Pre-Qualification Bid",
    description="Retrieve latest pre-qualification bid with all specifications and items.",
)
@pre_qualification_bid_bp.arguments(LatestPreQualificationBidQuerySchema, location="query")
@jwt_required()
def get_latest_pqb(args=None):
    return _handle_get_latest_pqb(args)



@pre_qualification_bid_bp.get("/<int:rec_id>")
@pre_qualification_bid_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def get_pqb(rec_id):
    rec = db.session.get(PreQualificationBid, rec_id)
    if not rec:
        step = db.session.get(ProjectStep, rec_id)
        if step and step.project_id:
            rec = PreQualificationBid.query.filter_by(project_id=step.project_id).order_by(PreQualificationBid.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", f"PreQualificationBid {rec_id} not found.", 404)
    return jsonify(_serialize_pqb(rec)), 200


@pre_qualification_bid_bp.post("")
@pre_qualification_bid_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def create_pqb():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = PreQualificationBidCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or data.pop("requirements", None) or []
    remarks_data = data.pop("remarks", None) or data.get("remark")

    pqb_fields = {k: v for k, v in data.items() if hasattr(PreQualificationBid, k)}
    if not pqb_fields.get("pqb_no") and data.get("bid_number"):
        pqb_fields["pqb_no"] = data["bid_number"]

    rec = PreQualificationBid(**pqb_fields)
    for idx, it in enumerate(items_data, start=1):
        desc = it.get("description") or f"Item {idx}"
        rec.items.append(PreQualificationBidItem(
            sr_no=it.get("sr_no") or idx,
            description=desc,
            unit=it.get("unit"),
            quantity=it.get("quantity"),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "pre_qualification_bid", rec.id, user_id)
    _save_remarks(rec.project_id, 1, rec.id, remarks_data, user_id)
    db.session.commit()
    return jsonify(_serialize_pqb(rec)), 201


@pre_qualification_bid_bp.patch("/<int:rec_id>")
@pre_qualification_bid_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def update_pqb(rec_id):
    user_id = _get_user_id()
    rec = db.session.get(PreQualificationBid, rec_id)
    if not rec:
        step = db.session.get(ProjectStep, rec_id)
        if step and step.project_id:
            rec = PreQualificationBid.query.filter_by(project_id=step.project_id).order_by(PreQualificationBid.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", f"PreQualificationBid {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = PreQualificationBidUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else data.pop("requirements", None)
    remarks_data = data.pop("remarks", None) if "remarks" in data else data.get("remark")

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if "bid_number" in data and data["bid_number"]:
        rec.pqb_no = data["bid_number"]

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(PreQualificationBidItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                unit=it.get("unit"),
                quantity=it.get("quantity"),
            ))

    _save_attachments(files, "pre_qualification_bid", rec.id, user_id)
    if remarks_data is not None:
        _save_remarks(rec.project_id, 1, rec.id, remarks_data, user_id)

    rec.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(_serialize_pqb(rec)), 200


@pre_qualification_bid_bp.delete("/<int:rec_id>")
@pre_qualification_bid_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def delete_pqb(rec_id):
    rec = db.session.get(PreQualificationBid, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"PreQualificationBid {rec_id} not found.", 404)
    db.session.delete(rec)
    db.session.commit()
    return jsonify({"success": True, "message": "Pre-qualification bid deleted successfully."}), 200


for sbp in (pre_qualification_bid_singular_bp,):
    sbp.route("/latest", methods=["GET"])(
        sbp.doc(
            security=[{"BearerAuth": []}],
            summary="Get Latest Pre-Qualification Bid",
            description="Retrieve latest pre-qualification bid with all specifications and items.",
        )(
            sbp.arguments(LatestPreQualificationBidQuerySchema, location="query")(
                jwt_required()(_handle_get_latest_pqb)
            )
        )
    )
    sbp.route("", methods=["GET"])(sbp.doc(security=[{"BearerAuth": []}])(jwt_required()(list_pqbs)))
    sbp.route("/<int:rec_id>", methods=["GET"])(sbp.doc(security=[{"BearerAuth": []}])(jwt_required()(get_pqb)))
    sbp.route("", methods=["POST"])(sbp.doc(security=[{"BearerAuth": []}])(jwt_required()(create_pqb)))
    sbp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(sbp.doc(security=[{"BearerAuth": []}])(jwt_required()(update_pqb)))
    sbp.route("/<int:rec_id>", methods=["DELETE"])(sbp.doc(security=[{"BearerAuth": []}])(jwt_required()(delete_pqb)))


# =========================================================================
# 2. BID DOCUMENT FOR PQB (FORM_02_PQB_BID_DOCUMENT)
# =========================================================================
def _serialize_pqb_doc(rec):
    atts = _serialize_attachments("pqb_bid_document", rec.id)
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "pqb_title": rec.pqb_title,
        "pqb_no": rec.pqb_no,
        "pqb_issue_date": rec.pqb_issue_date.isoformat() if rec.pqb_issue_date else None,
        "pqb_closing_date_time": rec.pqb_closing_date_time.isoformat() if rec.pqb_closing_date_time else None,
        "pqb_opening_date_time": rec.pqb_opening_date_time.isoformat() if rec.pqb_opening_date_time else None,
        "total_no_corrigendum_issued": rec.total_no_corrigendum_issued,
        "remark": rec.remark,
        "remarks": get_step_remarks_for_response(rec.project_id, 2, fallback_raw=rec.remark, entity_id=rec.id),
        "attachments": atts,
        "attachments_count": len(atts),
        "status": getattr(rec, "status", "completed") or "completed",
        "form_code": "FORM_02_PQB_BID_DOCUMENT",
        "items": [
            {
                "id": it.id,
                "pqb_bid_document_id": it.pqb_bid_document_id,
                "sr_no": it.sr_no,
                "description": it.description,
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "created_at": it.created_at.isoformat() if it.created_at else None,
                "updated_at": it.updated_at.isoformat() if it.updated_at else None,
            }
            for it in (rec.items or [])
        ],
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def _handle_get_latest_pqb_doc(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    query = PqbBidDocument.query
    if project_id is not None:
        try:
            pid = int(project_id)
            if pid <= 0:
                return _error("INVALID_PROJECT_ID", "project_id must be a positive integer.", 400)
        except (ValueError, TypeError):
            return _error("INVALID_PROJECT_ID", "project_id must be an integer.", 400)

        project = db.session.get(Project, pid)
        if not project:
            return _error("PROJECT_NOT_FOUND", f"Project {pid} not found.", 404)
        query = query.filter_by(project_id=pid)

    rec = query.order_by(PqbBidDocument.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "PQB bid document not found.", 404)

    serialized = _serialize_pqb_doc(rec)
    return jsonify({
        "pqb_no": rec.pqb_no,
        "items": serialized.get("items", []),
    }), 200


def list_pqb_docs():
    if request.args.get("latest") in ("true", "1"):
        return _handle_get_latest_pqb_doc()
    project_id = request.args.get("project_id", type=int)
    query = PqbBidDocument.query
    if project_id:
        query = query.filter_by(project_id=project_id)
    records = query.order_by(PqbBidDocument.id.desc()).all()
    return jsonify([_serialize_pqb_doc(r) for r in records]), 200


def get_pqb_doc(rec_id):
    rec = db.session.get(PqbBidDocument, rec_id)
    if not rec:
        step = db.session.get(ProjectStep, rec_id)
        if step and step.project_id:
            rec = PqbBidDocument.query.filter_by(project_id=step.project_id).order_by(PqbBidDocument.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", f"PqbBidDocument {rec_id} not found.", 404)
    return jsonify(_serialize_pqb_doc(rec)), 200


def create_pqb_doc():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = PqbBidDocumentCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    remarks_data = data.pop("remarks", None) or data.get("remark")

    rec = PqbBidDocument(**{k: v for k, v in data.items() if hasattr(PqbBidDocument, k)})
    for idx, it in enumerate(items_data, start=1):
        rec.items.append(PqbBidDocumentItem(
            sr_no=it.get("sr_no") or idx,
            description=it.get("description", ""),
            quantity=it.get("quantity"),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "pqb_bid_document", rec.id, user_id)
    _save_remarks(rec.project_id, 2, rec.id, remarks_data, user_id)
    db.session.commit()

    from app.routes.project_step import sync_project_steps_from_records
    sync_project_steps_from_records(project)

    return jsonify(_serialize_pqb_doc(rec)), 201


def update_pqb_doc(rec_id):
    user_id = _get_user_id()
    rec = db.session.get(PqbBidDocument, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"PqbBidDocument {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = PqbBidDocumentUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    remarks_data = data.pop("remarks", None) if "remarks" in data else data.get("remark")
    items_data = data.pop("items", None)

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)

    if items_data is not None:
        rec.items.clear()
        for idx, it in enumerate(items_data, start=1):
            rec.items.append(PqbBidDocumentItem(
                sr_no=it.get("sr_no") or idx,
                description=it.get("description", ""),
                quantity=it.get("quantity"),
            ))

    _save_attachments(files, "pqb_bid_document", rec.id, user_id)
    if remarks_data is not None:
        _save_remarks(rec.project_id, 2, rec.id, remarks_data, user_id)

    rec.updated_at = datetime.utcnow()
    db.session.commit()

    from app.routes.project_step import sync_project_steps_from_records
    proj = db.session.get(Project, rec.project_id)
    if proj:
        sync_project_steps_from_records(proj)

    return jsonify(_serialize_pqb_doc(rec)), 200


def delete_pqb_doc(rec_id):
    rec = db.session.get(PqbBidDocument, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"PqbBidDocument {rec_id} not found.", 404)
    project_id = rec.project_id
    atts = list_attachments(entity_type="pqb_bid_document", entity_id=rec_id)
    for a in atts:
        try:
            delete_attachment(a.id)
        except Exception:
            pass
    db.session.delete(rec)
    db.session.commit()

    from app.routes.project_step import sync_project_steps_from_records
    proj = db.session.get(Project, project_id)
    if proj:
        sync_project_steps_from_records(proj)

    return jsonify({"success": True, "message": "PQB Bid document deleted successfully."}), 200


for bp in (pqb_bid_document_bp, pqb_bid_document_singular_bp):
    bp.route("/latest", methods=["GET"])(
        bp.doc(
            security=[{"BearerAuth": []}],
            summary="Get Latest PQB Bid Document",
            description="Retrieve latest PQB bid document with all specifications and items.",
        )(
            jwt_required()(
                bp.arguments(LatestPqbBidDocumentQuerySchema, location="query")(
                    _handle_get_latest_pqb_doc
                )
            )
        )
    )
    bp.route("", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(list_pqb_docs)))
    bp.route("/<int:rec_id>", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(get_pqb_doc)))
    bp.route("", methods=["POST"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(create_pqb_doc)))
    bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(update_pqb_doc)))
    bp.route("/<int:rec_id>", methods=["DELETE"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(delete_pqb_doc)))


# =========================================================================
# 3. CORRIGENDUM (FORM_03_CORRIGENDUM)
# =========================================================================
def _get_corrigendum_baseline_snapshot(project_id: int) -> dict | None:
    """Return the latest preceding tender/enquiry or bid-document snapshot for a project, or None."""
    import json
    from app.models import (
        BidDocumentEoi,
        BidDocumentETender,
        BidDocumentGte,
        BidDocumentIcb,
        BidDocumentLte,
        BidDocumentSte,
        BidDocumentTechnoCommercial,
        ETender,
        GlobalTenderEnquiry,
    )
    from app.models.techno_commercial_tender import TechnoCommercialTender
    from app.models.international_competitive_bidding import InternationalCompetitiveBidding
    from app.models.customer_tender import CustomerTender
    from app.routes.phase1_extra_routes import (
        _serialize_bid_doc_eoi,
        _serialize_bid_doc_e_tender,
        _serialize_bid_doc_gte,
        _serialize_bid_doc_icb,
        _serialize_bid_doc_lte,
        _serialize_bid_doc_ste,
        _serialize_bid_doc_techno_commercial,
        _serialize_e_tender,
        _serialize_global_tender_enquiry,
        _serialize_techno_commercial_tender,
        _serialize_international_competitive_bidding,
    )
    from app.routes.customer_tender import _customer_tender_response

    def _ts(rec):
        dt = getattr(rec, "updated_at", None) or getattr(rec, "created_at", None) or datetime.min
        return dt.replace(tzinfo=None) if getattr(dt, "tzinfo", None) else dt

    def _latest(model):
        return (
            model.query.filter_by(project_id=project_id)
            .order_by(db.func.coalesce(model.updated_at, model.created_at).desc(), model.id.desc())
            .first()
        )

    def _serialize_candidate(fcode, sname, rec, serializer):
        data = serializer(rec)
        data["form_code"] = fcode
        data["step_name"] = sname
        return json.loads(json.dumps(data, default=str))

    # Map form_code -> (model, default_step_name, serializer)
    form_map = {
        "FORM_37_GTE": (GlobalTenderEnquiry, "Global Tender Enquiry (GTE)", _serialize_global_tender_enquiry),
        "FORM_38_BID_DOC_GTE": (BidDocumentGte, "Bid Document - GTE", _serialize_bid_doc_gte),
        "FORM_35_ICB": (InternationalCompetitiveBidding, "International Competitive Bidding (ICB)", _serialize_international_competitive_bidding),
        "FORM_36_BID_DOC_ICB": (BidDocumentIcb, "Bid Document - ICB", _serialize_bid_doc_icb),
        "FORM_30_TECHNO_COMMERCIAL_TENDER": (TechnoCommercialTender, "Techno Commercial Tender", _serialize_techno_commercial_tender),
        "FORM_33_STE": (TechnoCommercialTender, "Single Tender Enquiry (STE)", _serialize_techno_commercial_tender),
        "FORM_29_BID_DOC_TECHNO_COMMERCIAL": (BidDocumentTechnoCommercial, "Bid Document - Techno-Commercial Tender", _serialize_bid_doc_techno_commercial),
        "FORM_34_BID_DOC_STE": (BidDocumentSte, "Bid Document - STE", _serialize_bid_doc_ste),
        "FORM_04_LTE": (LimitedTenderEnquiry, "Limited Tender Enquiry (LTE)", _serialize_lte),
        "FORM_31_BID_DOC_LTE": (BidDocumentLte, "Bid Document - LTE", _serialize_bid_doc_lte),
        "FORM_13_PAC_TENDER": (CustomerTender, "PAC Tender", _customer_tender_response),
        "FORM_07_EOI": (ExpressionOfInterest, "Expression of Interest (EOI)", _serialize_eoi),
        "FORM_39_BID_DOC_EOI": (BidDocumentEoi, "Bid Document - EOI", _serialize_bid_doc_eoi),
        "FORM_01_PQB": (PreQualificationBid, "National Pre-Qualification Bid (PQB)", _serialize_pqb),
        "FORM_02_PQB_BID_DOCUMENT": (PqbBidDocument, "Bid Document - PQB", _serialize_pqb_doc),
    }

    # Prefer the latest preceding step in the project's step order
    steps = (
        ProjectStep.query.filter_by(project_id=project_id)
        .order_by(db.func.coalesce(ProjectStep.step_order, ProjectStep.step_number, 0).desc(), ProjectStep.id.desc())
        .all()
    )
    for step in steps:
        fcode = step.form_code
        if not fcode or fcode == "FORM_03_CORRIGENDUM":
            continue
        entry = form_map.get(fcode)
        if not entry:
            continue
        model, default_sname, serializer = entry
        rec = _latest(model)
        if rec:
            return _serialize_candidate(getattr(rec, "form_code", None) or fcode, step.step_name or default_sname, rec, serializer)

    candidates = []

    gte_rec = _latest(GlobalTenderEnquiry)
    if gte_rec:
        candidates.append((_ts(gte_rec), gte_rec.id, gte_rec.form_code or "FORM_37_GTE", "Global Tender Enquiry (GTE)", _serialize_global_tender_enquiry(gte_rec)))

    bid_gte_rec = _latest(BidDocumentGte)
    if bid_gte_rec:
        candidates.append((_ts(bid_gte_rec), bid_gte_rec.id, bid_gte_rec.form_code or "FORM_38_BID_DOC_GTE", "Bid Document - GTE", _serialize_bid_doc_gte(bid_gte_rec)))

    icb_rec = _latest(InternationalCompetitiveBidding)
    if icb_rec:
        candidates.append((_ts(icb_rec), icb_rec.id, "FORM_35_ICB", "International Competitive Bidding (ICB)", _serialize_international_competitive_bidding(icb_rec)))

    bid_icb_rec = _latest(BidDocumentIcb)
    if bid_icb_rec:
        candidates.append((_ts(bid_icb_rec), bid_icb_rec.id, bid_icb_rec.form_code or "FORM_36_BID_DOC_ICB", "Bid Document - ICB", _serialize_bid_doc_icb(bid_icb_rec)))

    tct_rec = _latest(TechnoCommercialTender)
    if tct_rec:
        fcode = tct_rec.form_code or "FORM_30_TECHNO_COMMERCIAL_TENDER"
        sname = "Single Tender Enquiry (STE)" if "33" in fcode or "STE" in fcode else "Techno Commercial Tender"
        candidates.append((_ts(tct_rec), tct_rec.id, fcode, sname, _serialize_techno_commercial_tender(tct_rec)))

    bid_tct_rec = _latest(BidDocumentTechnoCommercial)
    if bid_tct_rec:
        candidates.append((_ts(bid_tct_rec), bid_tct_rec.id, bid_tct_rec.form_code or "FORM_29_BID_DOC_TECHNO_COMMERCIAL", "Bid Document - Techno-Commercial Tender", _serialize_bid_doc_techno_commercial(bid_tct_rec)))

    bid_ste_rec = _latest(BidDocumentSte)
    if bid_ste_rec:
        candidates.append((_ts(bid_ste_rec), bid_ste_rec.id, bid_ste_rec.form_code or "FORM_34_BID_DOC_STE", "Bid Document - STE", _serialize_bid_doc_ste(bid_ste_rec)))

    lte_rec = _latest(LimitedTenderEnquiry)
    if lte_rec:
        candidates.append((_ts(lte_rec), lte_rec.id, "FORM_04_LTE", "Limited Tender Enquiry (LTE)", _serialize_lte(lte_rec)))

    bid_lte_rec = _latest(BidDocumentLte)
    if bid_lte_rec:
        candidates.append((_ts(bid_lte_rec), bid_lte_rec.id, bid_lte_rec.form_code or "FORM_31_BID_DOC_LTE", "Bid Document - LTE", _serialize_bid_doc_lte(bid_lte_rec)))

    pac_rec = _latest(CustomerTender)
    if pac_rec:
        candidates.append((_ts(pac_rec), pac_rec.id, "FORM_13_PAC_TENDER", "PAC Tender", _customer_tender_response(pac_rec)))

    eoi_rec = _latest(ExpressionOfInterest)
    if eoi_rec:
        candidates.append((_ts(eoi_rec), eoi_rec.id, "FORM_07_EOI", "Expression of Interest (EOI)", _serialize_eoi(eoi_rec)))

    bid_eoi_rec = _latest(BidDocumentEoi)
    if bid_eoi_rec:
        candidates.append((_ts(bid_eoi_rec), bid_eoi_rec.id, bid_eoi_rec.form_code or "FORM_39_BID_DOC_EOI", "Bid Document - EOI", _serialize_bid_doc_eoi(bid_eoi_rec)))

    pqb_rec = _latest(PreQualificationBid)
    if pqb_rec:
        candidates.append((_ts(pqb_rec), pqb_rec.id, "FORM_01_PQB", "National Pre-Qualification Bid (PQB)", _serialize_pqb(pqb_rec)))

    pqb_doc_rec = _latest(PqbBidDocument)
    if pqb_doc_rec:
        candidates.append((_ts(pqb_doc_rec), pqb_doc_rec.id, "FORM_02_PQB_BID_DOCUMENT", "Bid Document - PQB", _serialize_pqb_doc(pqb_doc_rec)))

    etender_rec = _latest(ETender)
    if etender_rec:
        candidates.append((_ts(etender_rec), etender_rec.id, etender_rec.form_code or "FORM_40_E_TENDER", "E-Tender", _serialize_e_tender(etender_rec)))

    bid_etender_rec = _latest(BidDocumentETender)
    if bid_etender_rec:
        candidates.append((_ts(bid_etender_rec), bid_etender_rec.id, bid_etender_rec.form_code or "FORM_41_BID_DOC_E_TENDER", "Bid Document - E-Tender", _serialize_bid_doc_e_tender(bid_etender_rec)))

    if not candidates:
        return None

    candidates.sort(key=lambda c: (c[0], c[1]), reverse=True)
    _, _, best_fcode, best_sname, best_data = candidates[0]
    best_data["form_code"] = best_fcode
    best_data["step_name"] = best_sname
    return json.loads(json.dumps(best_data, default=str))


def _serialize_corrigendum(rec):
    items_list = []
    if hasattr(rec, "items") and rec.items:
        for it in rec.items:
            item_dict = {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description or it.as_per_corrigendum or it.as_per_tender_doc or "",
                "unit": it.unit,
                "quantity": float(it.quantity) if it.quantity is not None else None,
            }
            if it.as_per_tender_doc:
                item_dict["as_per_tender_doc"] = it.as_per_tender_doc
            if it.as_per_corrigendum:
                item_dict["as_per_corrigendum"] = it.as_per_corrigendum
            items_list.append(item_dict)
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "corrigendum_no": rec.corrigendum_no,
        "against_ref_no": rec.against_ref_no,
        "ref_title": rec.ref_title,
        "issue_date": rec.issue_date.isoformat() if rec.issue_date else None,
        "closing_date_time": rec.closing_date_time.isoformat() if rec.closing_date_time else None,
        "opening_date_time": rec.opening_date_time.isoformat() if rec.opening_date_time else None,
        "payment_terms": rec.payment_terms,
        "emd": rec.emd,
        "delivery_schedule": rec.delivery_schedule,
        "tender_fee": rec.tender_fee,
        "technical_specifications": rec.technical_specifications,
        "items": items_list,
        "remark": rec.remark,
        "remarks": get_step_remarks_for_response(rec.project_id, 3, fallback_raw=rec.remark, entity_id=rec.id),
        "attachments": _serialize_attachments("corrigendum", rec.id),
        "tender_snapshot": _get_corrigendum_baseline_snapshot(rec.project_id),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


@corrigendum_bp.get("")
@corrigendum_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def list_corrigendums():
    if request.args.get("latest") in ("true", "1"):
        return get_latest_corrigendum()
    project_id = request.args.get("project_id", type=int) or request.args.get("projectId", type=int)
    query = Corrigendum.query
    if project_id:
        query = query.filter_by(project_id=project_id)
    records = query.order_by(Corrigendum.id.desc()).all()
    return jsonify([_serialize_corrigendum(r) for r in records]), 200


@corrigendum_bp.get("/<int:rec_id>")
@corrigendum_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def get_corrigendum(rec_id):
    rec = db.session.get(Corrigendum, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"Corrigendum {rec_id} not found.", 404)
    return jsonify(_serialize_corrigendum(rec)), 200


@corrigendum_bp.post("")
@corrigendum_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def create_corrigendum():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = CorrigendumCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    remarks_data = data.pop("remarks", None) or data.get("remark")

    rec = Corrigendum(**{k: v for k, v in data.items() if hasattr(Corrigendum, k)})
    if rec.tender_snapshot is None:
        rec.tender_snapshot = _get_corrigendum_baseline_snapshot(rec.project_id)

    for it in items_data:
        rec.items.append(CorrigendumItem(
            sr_no=it.get("sr_no"),
            as_per_tender_doc=it.get("as_per_tender_doc"),
            as_per_corrigendum=it.get("as_per_corrigendum"),
            description=it.get("description"),
            unit=it.get("unit"),
            quantity=it.get("quantity"),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "corrigendum", rec.id, user_id)
    _save_remarks(rec.project_id, 3, rec.id, remarks_data, user_id)

    db.session.commit()
    return jsonify(_serialize_corrigendum(rec)), 201


@corrigendum_bp.patch("/<int:rec_id>")
@corrigendum_bp.put("/<int:rec_id>")
@corrigendum_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def update_corrigendum(rec_id):
    user_id = _get_user_id()
    rec = db.session.get(Corrigendum, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"Corrigendum {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = CorrigendumUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    remarks_data = data.pop("remarks", None) if "remarks" in data else data.get("remark")

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(CorrigendumItem(
                sr_no=it.get("sr_no"),
                as_per_tender_doc=it.get("as_per_tender_doc"),
                as_per_corrigendum=it.get("as_per_corrigendum"),
                description=it.get("description"),
                unit=it.get("unit"),
                quantity=it.get("quantity"),
            ))

    _save_attachments(files, "corrigendum", rec.id, user_id)
    if remarks_data is not None:
        _save_remarks(rec.project_id, 3, rec.id, remarks_data, user_id)

    rec.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(_serialize_corrigendum(rec)), 200


@corrigendum_bp.delete("/<int:rec_id>")
@corrigendum_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def delete_corrigendum(rec_id):
    rec = db.session.get(Corrigendum, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"Corrigendum {rec_id} not found.", 404)
    db.session.delete(rec)
    db.session.commit()
    return jsonify({"success": True, "message": "Corrigendum deleted successfully."}), 200


def get_latest_corrigendum(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    if not project_id:
        return _error("PROJECT_ID_REQUIRED", "project_id query parameter is required.", 400)

    try:
        pid = int(project_id)
        if pid <= 0:
            return _error("INVALID_PROJECT_ID", "project_id must be a positive integer.", 400)
    except (ValueError, TypeError):
        return _error("INVALID_PROJECT_ID", "project_id must be an integer.", 400)

    project = db.session.get(Project, pid)
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {pid} not found.", 404)

    rec = Corrigendum.query.filter_by(project_id=pid).order_by(Corrigendum.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", f"No corrigendum found for project {pid}.", 404)

    return jsonify(_serialize_corrigendum(rec)), 200


@corrigendum_bp.get("/latest-tender")
@corrigendum_bp.doc(
    security=[{"BearerAuth": []}],
    summary="Get Latest Preceding Tender for Corrigendum",
    description="Find and return the latest preceding tender/enquiry step (ICB, Techno Commercial, PAC, EOI, PQB, LTE, STE) with all specifications and line items.",
)
@jwt_required()
def get_corrigendum_latest_tender():
    project_id = request.args.get("project_id", type=int) or request.args.get("projectId", type=int)
    if not project_id:
        return _error("PROJECT_ID_REQUIRED", "project_id query parameter is required.", 400)

    snapshot = _get_corrigendum_baseline_snapshot(project_id)
    if not snapshot:
        return _error("NOT_FOUND", f"No preceding tender/enquiry records found for project {project_id}.", 404)

    return jsonify(snapshot), 200


# Wire Corrigendum Blueprints
for bp in (corrigendum_bp,):
    bp.route("/latest", methods=["GET"])(
        bp.doc(
            security=[{"BearerAuth": []}],
            summary="Get Latest Corrigendum",
            description="Retrieve latest corrigendum for a given project_id.",
        )(
            jwt_required()(
                bp.arguments(LatestCorrigendumQuerySchema, location="query")(
                    bp.response(200, LatestCorrigendumResponseSchema)(
                        get_latest_corrigendum
                    )
                )
            )
        )
    )
    if bp != corrigendum_bp:
        bp.route("", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(list_corrigendums)))
        bp.route("/<int:rec_id>", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(get_corrigendum)))
        bp.route("", methods=["POST"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(create_corrigendum)))
        bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(update_corrigendum)))
        bp.route("/<int:rec_id>", methods=["DELETE"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(delete_corrigendum)))
        bp.route("/latest-tender", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(get_corrigendum_latest_tender)))


# =========================================================================
# 4. LIMITED TENDER ENQUIRY (FORM_04_LTE)
# =========================================================================
def _serialize_lte(rec):
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "pqb_no": rec.pqb_no,
        "tender_title": rec.tender_title,
        "tender_enquiry_no": rec.tender_enquiry_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "bid_submission_due_date_time": rec.bid_submission_due_date_time.isoformat() if rec.bid_submission_due_date_time else None,
        "bid_opening_date_time": rec.bid_opening_date_time.isoformat() if rec.bid_opening_date_time else None,
        "tender_fee": float(rec.tender_fee) if rec.tender_fee is not None else None,
        "emd": float(rec.emd) if rec.emd is not None else None,
        "tender_validity": rec.tender_validity,
        "remark": rec.remark,
        "remarks": get_step_remarks_for_response(rec.project_id, 4, fallback_raw=rec.remark, entity_id=rec.id),
        "items": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "unit": it.unit,
                "quantity": float(it.quantity) if it.quantity is not None else None,
            }
            for it in (rec.items or [])
        ],
        "attachments": _serialize_attachments("limited_tender_enquiry", rec.id),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


@limited_tender_enquiry_bp.get("")
@limited_tender_enquiry_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def list_ltes():
    if request.args.get("latest") in ("true", "1"):
        return _handle_get_latest_lte()
    project_id = request.args.get("project_id", type=int)
    query = LimitedTenderEnquiry.query
    if project_id:
        query = query.filter_by(project_id=project_id)
    records = query.order_by(LimitedTenderEnquiry.id.desc()).all()
    return jsonify([_serialize_lte(r) for r in records]), 200


def _handle_get_latest_lte(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    query = LimitedTenderEnquiry.query
    if project_id is not None:
        try:
            pid = int(project_id)
            if pid <= 0:
                return _error("INVALID_PROJECT_ID", "project_id must be a positive integer.", 400)
        except (ValueError, TypeError):
            return _error("INVALID_PROJECT_ID", "project_id must be an integer.", 400)

        project = db.session.get(Project, pid)
        if not project:
            return _error("PROJECT_NOT_FOUND", f"Project {pid} not found.", 404)
        query = query.filter_by(project_id=pid)

    rec = query.order_by(LimitedTenderEnquiry.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Limited tender enquiry not found.", 404)

    return jsonify(_serialize_lte(rec)), 200


@limited_tender_enquiry_bp.get("/latest")
@limited_tender_enquiry_bp.doc(
    security=[{"BearerAuth": []}],
    summary="Get Latest Limited Tender Enquiry",
    description="Retrieve latest limited tender enquiry with all specifications and items.",
)
@limited_tender_enquiry_bp.arguments(LatestLimitedTenderEnquiryQuerySchema, location="query")
@jwt_required()
def get_latest_lte(args=None):
    return _handle_get_latest_lte(args)

@limited_tender_enquiry_bp.get("/<int:rec_id>")
@limited_tender_enquiry_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def get_lte(rec_id):
    rec = db.session.get(LimitedTenderEnquiry, rec_id)
    if not rec:
        step = db.session.get(ProjectStep, rec_id)
        if step and step.project_id:
            rec = LimitedTenderEnquiry.query.filter_by(project_id=step.project_id).order_by(LimitedTenderEnquiry.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", f"LimitedTenderEnquiry {rec_id} not found.", 404)
    return jsonify(_serialize_lte(rec)), 200


@limited_tender_enquiry_bp.post("")
@limited_tender_enquiry_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def create_lte():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = LimitedTenderEnquiryCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or data.pop("requirements", None) or []
    remarks_data = data.pop("remarks", None) or data.get("remark")

    rec = LimitedTenderEnquiry(**{k: v for k, v in data.items() if hasattr(LimitedTenderEnquiry, k)})
    for it in items_data:
        rec.items.append(LimitedTenderEnquiryItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            unit=it.get("unit"),
            quantity=it.get("quantity"),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "limited_tender_enquiry", rec.id, user_id)
    _save_remarks(rec.project_id, 4, rec.id, remarks_data, user_id)
    db.session.commit()
    return jsonify(_serialize_lte(rec)), 201


@limited_tender_enquiry_bp.patch("/<int:rec_id>")
@limited_tender_enquiry_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def update_lte(rec_id):
    user_id = _get_user_id()
    rec = db.session.get(LimitedTenderEnquiry, rec_id)
    if not rec:
        step = db.session.get(ProjectStep, rec_id)
        if step and step.project_id:
            rec = LimitedTenderEnquiry.query.filter_by(project_id=step.project_id).order_by(LimitedTenderEnquiry.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", f"LimitedTenderEnquiry {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = LimitedTenderEnquiryUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else data.pop("requirements", None)
    remarks_data = data.pop("remarks", None) if "remarks" in data else data.get("remark")

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if "bid_number" in data and data["bid_number"]:
        rec.pqb_no = data["bid_number"]

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(LimitedTenderEnquiryItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                unit=it.get("unit"),
                quantity=it.get("quantity"),
            ))

    _save_attachments(files, "limited_tender_enquiry", rec.id, user_id)
    if remarks_data is not None:
        _save_remarks(rec.project_id, 4, rec.id, remarks_data, user_id)

    rec.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(_serialize_lte(rec)), 200


@limited_tender_enquiry_bp.delete("/<int:rec_id>")
@limited_tender_enquiry_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def delete_lte(rec_id):
    rec = db.session.get(LimitedTenderEnquiry, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"LimitedTenderEnquiry {rec_id} not found.", 404)
    db.session.delete(rec)
    db.session.commit()
    return jsonify({"success": True, "message": "Limited tender enquiry deleted successfully."}), 200


# =========================================================================
# 5. NOTIFICATION OF AWARD OF CONTRACT (FORM_05_NAC)
# =========================================================================
def _serialize_nac(rec):
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "nac_no": rec.nac_no,
        "nac_date": rec.nac_date.isoformat() if rec.nac_date else None,
        "nac_title": rec.nac_title,
        "currency": rec.currency,
        "remark": rec.remark,
        "remarks": get_step_remarks_for_response(rec.project_id, 5, fallback_raw=rec.remark, entity_id=rec.id),
        "items": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "per_unit_price": float(it.per_unit_price) if it.per_unit_price is not None else None,
                "total_amount": float(it.total_amount) if it.total_amount is not None else None,
                "currency": it.currency,
            }
            for it in (rec.items or [])
        ],
        "awarded_materials": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "per_unit_price": float(it.per_unit_price) if it.per_unit_price is not None else None,
                "total_amount": float(it.total_amount) if it.total_amount is not None else None,
                "currency": it.currency,
            }
            for it in (rec.items or [])
        ],
        "attachments": _serialize_attachments("notification_award", rec.id),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


@notification_award_bp.get("")
@notification_award_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def list_nacs():
    project_id = request.args.get("project_id", type=int)
    query = NotificationAward.query
    if project_id:
        query = query.filter_by(project_id=project_id)
    records = query.order_by(NotificationAward.id.desc()).all()
    return jsonify([_serialize_nac(r) for r in records]), 200


@notification_award_bp.get("/<int:rec_id>")
@notification_award_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def get_nac(rec_id):
    rec = db.session.get(NotificationAward, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"NotificationAward {rec_id} not found.", 404)
    return jsonify(_serialize_nac(rec)), 200


@notification_award_bp.post("")
@notification_award_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def create_nac():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = NotificationAwardCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or data.pop("awarded_materials", None) or []
    remarks_data = data.pop("remarks", None) or data.get("remark")

    rec = NotificationAward(**{k: v for k, v in data.items() if hasattr(NotificationAward, k)})
    for it in items_data:
        rec.items.append(NotificationAwardItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            quantity=it.get("quantity"),
            per_unit_price=it.get("per_unit_price"),
            total_amount=it.get("total_amount"),
            currency=it.get("currency"),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "notification_award", rec.id, user_id)
    _save_remarks(rec.project_id, 5, rec.id, remarks_data, user_id)
    db.session.commit()
    return jsonify(_serialize_nac(rec)), 201


@notification_award_bp.patch("/<int:rec_id>")
@notification_award_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def update_nac(rec_id):
    user_id = _get_user_id()
    rec = db.session.get(NotificationAward, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"NotificationAward {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = NotificationAwardUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else data.pop("awarded_materials", None)
    remarks_data = data.pop("remarks", None) if "remarks" in data else data.get("remark")

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if "bid_number" in data and data["bid_number"]:
        rec.pqb_no = data["bid_number"]

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(NotificationAwardItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                quantity=it.get("quantity"),
                per_unit_price=it.get("per_unit_price"),
                total_amount=it.get("total_amount"),
                currency=it.get("currency"),
            ))

    _save_attachments(files, "notification_award", rec.id, user_id)
    if remarks_data is not None:
        _save_remarks(rec.project_id, 5, rec.id, remarks_data, user_id)

    rec.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(_serialize_nac(rec)), 200


@notification_award_bp.delete("/<int:rec_id>")
@notification_award_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def delete_nac(rec_id):
    rec = db.session.get(NotificationAward, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"NotificationAward {rec_id} not found.", 404)
    db.session.delete(rec)
    db.session.commit()
    return jsonify({"success": True, "message": "Notification of award deleted successfully."}), 200


# =========================================================================
# 6. CONSULTANCY INVOICE (FORM_06_CONSULTANCY_INVOICE)
# =========================================================================
def _serialize_consultancy_invoice(rec):
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "invoice_no": rec.invoice_no,
        "invoice_date": rec.invoice_date.isoformat() if rec.invoice_date else None,
        "party_name": rec.party_name,
        "invoice_reference": rec.invoice_reference,
        "total_value_eur": float(rec.total_value_eur) if rec.total_value_eur is not None else None,
        "remark": rec.remark,
        "remarks": get_step_remarks_for_response(rec.project_id, 6, fallback_raw=rec.remark, entity_id=rec.id),
        "attachments": _serialize_attachments("consultancy_invoice", rec.id),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


@consultancy_invoice_bp.get("")
@consultancy_invoice_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def list_consultancy_invoices():
    project_id = request.args.get("project_id", type=int)
    query = ConsultancyInvoice.query
    if project_id:
        query = query.filter_by(project_id=project_id)
    records = query.order_by(ConsultancyInvoice.id.desc()).all()
    return jsonify([_serialize_consultancy_invoice(r) for r in records]), 200


@consultancy_invoice_bp.get("/<int:rec_id>")
@consultancy_invoice_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def get_consultancy_invoice(rec_id):
    rec = db.session.get(ConsultancyInvoice, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ConsultancyInvoice {rec_id} not found.", 404)
    return jsonify(_serialize_consultancy_invoice(rec)), 200


@consultancy_invoice_bp.post("")
@consultancy_invoice_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def create_consultancy_invoice():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = ConsultancyInvoiceCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    remarks_data = data.pop("remarks", None) or data.get("remark")
    rec = ConsultancyInvoice(**{k: v for k, v in data.items() if hasattr(ConsultancyInvoice, k)})
    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "consultancy_invoice", rec.id, user_id)
    _save_remarks(rec.project_id, 6, rec.id, remarks_data, user_id)
    db.session.commit()
    return jsonify(_serialize_consultancy_invoice(rec)), 201


@consultancy_invoice_bp.patch("/<int:rec_id>")
@consultancy_invoice_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def update_consultancy_invoice(rec_id):
    user_id = _get_user_id()
    rec = db.session.get(ConsultancyInvoice, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ConsultancyInvoice {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = ConsultancyInvoiceUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    remarks_data = data.pop("remarks", None) if "remarks" in data else data.get("remark")
    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if "bid_number" in data and data["bid_number"]:
        rec.pqb_no = data["bid_number"]

    _save_attachments(files, "consultancy_invoice", rec.id, user_id)
    if remarks_data is not None:
        _save_remarks(rec.project_id, 6, rec.id, remarks_data, user_id)

    rec.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(_serialize_consultancy_invoice(rec)), 200


@consultancy_invoice_bp.delete("/<int:rec_id>")
@consultancy_invoice_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def delete_consultancy_invoice(rec_id):
    rec = db.session.get(ConsultancyInvoice, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ConsultancyInvoice {rec_id} not found.", 404)
    db.session.delete(rec)
    db.session.commit()
    return jsonify({"success": True, "message": "Consultancy invoice deleted successfully."}), 200


# =========================================================================
# 7. EXPRESSION OF INTEREST (FORM_07_EOI)
# =========================================================================
def _serialize_eoi(rec):
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "eoi_title": rec.eoi_title,
        "eoi_no": rec.eoi_no,
        "tender_title": rec.eoi_title,
        "tender_enquiry_no": rec.eoi_no,
        "eoi_date": rec.eoi_date.isoformat() if rec.eoi_date else None,
        "eoi_closing_date_time": rec.eoi_closing_date_time.isoformat() if rec.eoi_closing_date_time else None,
        "eoi_opening_date_time": rec.eoi_opening_date_time.isoformat() if rec.eoi_opening_date_time else None,
        "mode_of_submission": rec.mode_of_submission,
        "supply_location": rec.supply_location,
        "remark": rec.remark,
        "remarks": get_step_remarks_for_response(rec.project_id, 7, fallback_raw=rec.remark, entity_id=rec.id),
        "items": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "unit": it.unit,
                "quantity": float(it.quantity) if it.quantity is not None else None,
            }
            for it in (rec.items or [])
        ],
        "attachments": _serialize_attachments("expression_of_interest", rec.id),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_get_latest_expression_of_interest(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    query = ExpressionOfInterest.query
    if project_id is not None:
        try:
            pid = int(project_id)
            if pid <= 0:
                return _error("INVALID_PROJECT_ID", "project_id must be a positive integer.", 400)
        except (ValueError, TypeError):
            return _error("INVALID_PROJECT_ID", "project_id must be an integer.", 400)

        project = db.session.get(Project, pid)
        if not project:
            return _error("PROJECT_NOT_FOUND", f"Project {pid} not found.", 404)
        query = query.filter_by(project_id=pid)

    rec = query.order_by(ExpressionOfInterest.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Expression of interest not found.", 404)

    return jsonify(_serialize_eoi(rec)), 200


@expression_of_interest_bp.get("")
@expression_of_interest_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def list_eois():
    if request.args.get("latest") in ("true", "1"):
        return handle_get_latest_expression_of_interest()
    project_id = request.args.get("project_id", type=int)
    query = ExpressionOfInterest.query
    if project_id:
        query = query.filter_by(project_id=project_id)
    records = query.order_by(ExpressionOfInterest.id.desc()).all()
    return jsonify([_serialize_eoi(r) for r in records]), 200


@expression_of_interest_bp.get("/<int:rec_id>")
@expression_of_interest_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def get_eoi(rec_id):
    rec = db.session.get(ExpressionOfInterest, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ExpressionOfInterest {rec_id} not found.", 404)
    return jsonify(_serialize_eoi(rec)), 200


@expression_of_interest_bp.post("")
@expression_of_interest_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def create_eoi():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = ExpressionOfInterestCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or data.pop("requirements", None) or []
    remarks_data = data.pop("remarks", None) or data.get("remark")

    rec = ExpressionOfInterest(**{k: v for k, v in data.items() if hasattr(ExpressionOfInterest, k)})
    for it in items_data:
        rec.items.append(ExpressionOfInterestItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            unit=it.get("unit"),
            quantity=it.get("quantity"),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "expression_of_interest", rec.id, user_id)
    _save_remarks(rec.project_id, 7, rec.id, remarks_data, user_id)
    db.session.commit()
    return jsonify(_serialize_eoi(rec)), 201


@expression_of_interest_bp.patch("/<int:rec_id>")
@expression_of_interest_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def update_eoi(rec_id):
    user_id = _get_user_id()
    rec = db.session.get(ExpressionOfInterest, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ExpressionOfInterest {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = ExpressionOfInterestUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else data.pop("requirements", None)
    remarks_data = data.pop("remarks", None) if "remarks" in data else data.get("remark")

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if "bid_number" in data and data["bid_number"]:
        rec.pqb_no = data["bid_number"]

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(ExpressionOfInterestItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                unit=it.get("unit"),
                quantity=it.get("quantity"),
            ))

    _save_attachments(files, "expression_of_interest", rec.id, user_id)
    if remarks_data is not None:
        _save_remarks(rec.project_id, 7, rec.id, remarks_data, user_id)

    rec.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(_serialize_eoi(rec)), 200


@expression_of_interest_bp.delete("/<int:rec_id>")
@expression_of_interest_bp.doc(security=[{"BearerAuth": []}])
@jwt_required()
def delete_eoi(rec_id):
    rec = db.session.get(ExpressionOfInterest, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ExpressionOfInterest {rec_id} not found.", 404)
    db.session.delete(rec)
    db.session.commit()
    return jsonify({"success": True, "message": "Expression of interest deleted successfully."}), 200


for bp in (expression_of_interest_bp,):
    bp.route("/latest", methods=["GET"])(
        bp.doc(
            security=[{"BearerAuth": []}],
            summary="Get Latest Expression of Interest",
            description="Retrieve latest expression of interest with all specifications and items.",
        )(
            bp.arguments(LatestExpressionOfInterestQuerySchema, location="query")(
                jwt_required()(handle_get_latest_expression_of_interest)
            )
        )
    )
    if bp != expression_of_interest_bp:
        bp.route("", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(list_eois)))
        bp.route("/<int:rec_id>", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(get_eoi)))
        bp.route("", methods=["POST"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(create_eoi)))
        bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(update_eoi)))
        bp.route("/<int:rec_id>", methods=["DELETE"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(delete_eoi)))

