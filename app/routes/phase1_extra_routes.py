from datetime import date, datetime
from decimal import Decimal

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
    BidDocumentEoi,
    BidDocumentEoiItem,
    BidDocumentETender,
    BidDocumentETenderItem,
    BidDocumentGte,
    BidDocumentGteItem,
    ClarificationDocumentSubmitted,
    ClarificationRequestReceived,
    ETender,
    ETenderItem,
    BidDocumentIcb,
    BidDocumentIcbItem,
    BidDocumentLte,
    BidDocumentLteItem,
    BidDocumentSte,
    BidDocumentSteItem,
    BidDocumentTechnoCommercial,
    BidDocumentTechnoCommercialItem,
    GlobalTenderEnquiry,
    GlobalTenderEnquiryItem,
    InternationalCompetitiveBidding,
    InternationalCompetitiveBiddingItem,
    PreQualificationBid,
    Project,
    ProjectStep,
    TechnoCommercialTender,
    TechnoCommercialTenderItem,
)
from app.schemas.phase1 import (
    BidDocumentEoiCreateSchema,
    BidDocumentEoiUpdateSchema,
    BidDocumentEoiCreateSchema,
    BidDocumentEoiUpdateSchema,
    BidDocumentETenderCreateSchema,
    BidDocumentETenderUpdateSchema,
    BidDocumentGteCreateSchema,
    BidDocumentGteUpdateSchema,
    ClarificationDocumentSubmittedCreateSchema,
    ClarificationDocumentSubmittedUpdateSchema,
    ClarificationRequestReceivedCreateSchema,
    ClarificationRequestReceivedUpdateSchema,
    ETenderCreateSchema,
    ETenderUpdateSchema,
    BidDocumentIcbCreateSchema,
    BidDocumentIcbUpdateSchema,
    GlobalTenderEnquiryCreateSchema,
    GlobalTenderEnquiryUpdateSchema,
    LatestBidDocumentIcbQuerySchema,
    LatestBidDocumentIcbResponseSchema,
    BidDocumentLteCreateSchema,
    BidDocumentLteUpdateSchema,
    BidDocumentSteCreateSchema,
    BidDocumentSteUpdateSchema,
    BidDocumentTechnoCommercialCreateSchema,
    BidDocumentTechnoCommercialUpdateSchema,
    LatestBidDocumentTechnoCommercialQuerySchema,
    LatestBidDocumentTechnoCommercialResponseSchema,
    InternationalCompetitiveBiddingCreateSchema,
    InternationalCompetitiveBiddingUpdateSchema,
    LatestBidDocumentLteQuerySchema,
    LatestBidDocumentLteResponseSchema,
    LatestBidDocumentSteQuerySchema,
    LatestBidDocumentSteResponseSchema,
    LatestInternationalCompetitiveBiddingQuerySchema,
    LatestInternationalCompetitiveBiddingResponseSchema,
    LatestSingleTenderEnquiryQuerySchema,
    LatestSingleTenderEnquiryResponseSchema,
    LatestTechnoCommercialTenderQuerySchema,
    LatestTechnoCommercialTenderResponseSchema,
    TechnoCommercialTenderCreateSchema,
    TechnoCommercialTenderUpdateSchema,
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
# 1. Bid Document Techno-Commercial
bid_document_techno_commercial_bp = Blueprint(
    "bid_document_techno_commercial",
    __name__,
    url_prefix="/api/v1/bid-document-techno-commercial",
    description="Bid Document Techno-Commercial APIs",
)


# 2. Form 30/33: Techno-Commercial Tender / Single Tender Enquiry (STE)
techno_commercial_tender_bp = Blueprint(
    "techno_commercial_tenders",
    __name__,
    url_prefix="/api/v1/techno-commercial-tenders",
    description="Techno-Commercial Tenders APIs",
)



single_tender_enquiries_bp = Blueprint(
    "single_tender_enquiries",
    __name__,
    url_prefix="/api/v1/single-tender-enquiries",
    description="Single Tender Enquiry APIs",
)




# 3. Bid Document LTE
bid_document_lte_bp = Blueprint(
    "bid_document_lte",
    __name__,
    url_prefix="/api/v1/bid-document-lte",
    description="Bid Document LTE APIs",
)


# 4. Form 34: Bid Document STE
bid_document_ste_bp = Blueprint(
    "bid_document_ste",
    __name__,
    url_prefix="/api/v1/bid-document-ste",
    description="Bid Document STE APIs",
)


# 5. Form 35: International Competitive Bidding (ICB)
international_competitive_biddings_bp = Blueprint(
    "international_competitive_biddings",
    __name__,
    url_prefix="/api/v1/international-competitive-biddings",
    description="International Competitive Biddings APIs",
)


# 6. Form 36: Bid Document ICB
bid_document_icb_bp = Blueprint(
    "bid_document_icb",
    __name__,
    url_prefix="/api/v1/bid-document-icb",
    description="Bid Document ICB APIs",
)


# 7. Form 37: Global Tender Enquiry (GTE)
global_tender_enquiries_bp = Blueprint(
    "global_tender_enquiries",
    __name__,
    url_prefix="/api/v1/global-tender-enquiries",
    description="Global Tender Enquiries APIs",
)


# 8. Form 38: Bid Document GTE
bid_document_gte_bp = Blueprint(
    "bid_document_gte",
    __name__,
    url_prefix="/api/v1/bid-document-gte",
    description="Bid Document GTE APIs",
)


# 9. Form 39: Bid Document EOI
bid_document_eoi_bp = Blueprint(
    "bid_document_eoi",
    __name__,
    url_prefix="/api/v1/bid-document-eoi",
    description="Bid Document EOI APIs",
)


# 10. Form 40: E-Tender
e_tenders_bp = Blueprint(
    "e_tenders",
    __name__,
    url_prefix="/api/v1/e-tenders",
    description="E-Tenders APIs",
)


# 11. Form 41: Bid Document E-Tender
bid_document_e_tender_bp = Blueprint(
    "bid_document_e_tender",
    __name__,
    url_prefix="/api/v1/bid-document-e-tender",
    description="Bid Document E-Tender APIs",
)


# 12. Form 42: Clarification / Shortfall Documents Request Received
clarification_requests_received_bp = Blueprint(
    "clarification_requests_received",
    __name__,
    url_prefix="/api/v1/clarification-requests-received",
    description="Clarification / Shortfall Documents Request Received APIs",
)


# 13. Form 43: Clarification / Shortfall Documents Submitted
clarification_documents_submitted_bp = Blueprint(
    "clarification_documents_submitted",
    __name__,
    url_prefix="/api/v1/clarification-documents-submitted",
    description="Clarification / Shortfall Documents Submitted APIs",
)


EXTRA_BLUEPRINTS = [
    bid_document_techno_commercial_bp,
    techno_commercial_tender_bp,
    single_tender_enquiries_bp,
    bid_document_lte_bp,
    bid_document_ste_bp,
    international_competitive_biddings_bp,
    bid_document_icb_bp,
    global_tender_enquiries_bp,
    bid_document_gte_bp,
    bid_document_eoi_bp,
    e_tenders_bp,
    bid_document_e_tender_bp,
    clarification_requests_received_bp,
    clarification_documents_submitted_bp,
]


# =========================================================================
# COMMON HELPERS
# =========================================================================
def _make_json_serializable(obj):
    if obj is None:
        return None
    if isinstance(obj, (date, datetime)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, dict):
        return {str(k): _make_json_serializable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_make_json_serializable(v) for v in obj]
    return obj


def _get_step_num_for_form(project_id: int, possible_codes: list[str], default: int) -> int:
    try:
        step = ProjectStep.query.filter(
            ProjectStep.project_id == project_id,
            ProjectStep.form_code.in_(possible_codes),
        ).first()
        if step and step.step_number:
            return step.step_number
    except Exception:
        pass
    return default


def _extract_payload_and_files():
    return _base_extract_payload_and_files(include_all_files=True)


def _get_user_id():
    try:
        identity = get_jwt_identity()
        return int(identity) if identity is not None else 1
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


def _serialize_attachments(entity_type: str, entity_id: int):
    try:
        atts = list_attachments(entity_type=entity_type, entity_id=entity_id)
        return [
            {
                "id": a.id,
                "file_name": a.file_name,
                "filename": a.file_name,
                "file_url": f"/api/v1/attachments/{a.id}/download",
                "download_url": f"/api/v1/attachments/{a.id}/download",
                "preview_url": f"/api/v1/attachments/{a.id}/preview",
                "content_type": a.content_type,
                "file_size": a.file_size,
                "uploaded_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in atts
        ]
    except Exception:
        return []


def _save_remarks(project_id: int, step_number: int, entity_id: int, remarks_data, user_id: int):
    if remarks_data is None:
        return
    from app.services.step_remark_service import sync_step_remarks
    if isinstance(remarks_data, str):
        remarks_list = [{"remark": remarks_data.strip(), "user_id": user_id}] if remarks_data.strip() else []
    elif isinstance(remarks_data, list):
        remarks_list = remarks_data
    else:
        return
    try:
        sync_step_remarks(
            project_id=project_id,
            step_number=step_number,
            remarks_data=remarks_list,
            default_user_id=user_id,
            entity_id=entity_id,
        )
    except Exception as e:
        current_app.logger.warning(f"Error saving remarks: {e}")


def _sync_step(project_id: int, form_code: str, status: str, data_dict: dict):
    try:
        from app.routes.project_step import sync_project_steps_from_records
        project = db.session.get(Project, project_id)
        if not project:
            return
        sync_project_steps_from_records(project)

        possible_codes = [form_code]

        step = ProjectStep.query.filter(
            ProjectStep.project_id == project_id,
            ProjectStep.form_code.in_(possible_codes),
        ).first()

        if not step:
            from app.models.form_definition import FormDefinition
            fdef = FormDefinition.query.filter(FormDefinition.form_code.in_(possible_codes)).first()
            max_order = (
                db.session.query(db.func.max(ProjectStep.step_order))
                .filter_by(project_id=project_id)
                .scalar()
                or 0
            )
            max_step_num = (
                db.session.query(db.func.max(ProjectStep.step_number))
                .filter_by(project_id=project_id)
                .scalar()
                or 0
            )
            step = ProjectStep(
                project_id=project_id,
                step_order=max_order + 1,
                step_number=max(max_order + 1, max_step_num + 1),
                form_code=form_code,
                step_name=fdef.name if fdef else form_code,
                description=fdef.description if fdef else "",
                status=status or "completed",
                progress_percentage=100 if (status or "completed") == "completed" else 50,
                completed_at=datetime.utcnow() if (status or "completed") == "completed" else None,
                data={},
            )
            db.session.add(step)
            db.session.flush()

        if step:
            step.status = status or "completed"
            step.progress_percentage = 100 if step.status == "completed" else 50
            if step.status == "completed" and not step.completed_at:
                step.completed_at = datetime.utcnow()
            s_data = dict(step.data or {}) if isinstance(step.data, dict) else {}
            s_data.update(_make_json_serializable(data_dict) or {})
            s_data["_synced_from_record"] = True
            step.data = s_data
            db.session.commit()
    except Exception as exc:
        db.session.rollback()
        current_app.logger.warning(f"Failed to sync step {form_code} for project {project_id}: {exc}")


# =========================================================================
# 1. FORM_29_BID_DOC_TECHNO_COMMERCIAL
# =========================================================================
def _serialize_bid_doc_techno_commercial(rec):
    atts = _serialize_attachments("bid_document_techno_commercial", rec.id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_29_BID_DOC_TECHNO_COMMERCIAL"],
        default=29,
    )
    remarks = get_step_remarks_for_response(
        rec.project_id,
        step_num,
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    if not remarks and step_num != 29:
        remarks = get_step_remarks_for_response(
            rec.project_id,
            29,
            fallback_raw=rec.remark,
            entity_id=rec.id,
        )
    items = [
        {
            "id": it.id,
            "sr_no": it.sr_no,
            "description": it.description,
            "hsn_sac": it.hsn_sac,
            "quantity": float(it.quantity) if it.quantity is not None else None,
            "unit_price": float(it.unit_price) if it.unit_price is not None else None,
            "total_amount": float(it.total_amount) if it.total_amount is not None else None,
        }
        for it in (rec.items or [])
    ]
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "customer_name": rec.customer_name,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "closing_date_time": rec.closing_date_time.isoformat() if rec.closing_date_time else None,
        "opening_date_time": rec.opening_date_time.isoformat() if rec.opening_date_time else None,
        "total_no_corrigendum_issued": rec.total_no_corrigendum_issued,
        "bid_submission_date": rec.bid_submission_date.isoformat() if rec.bid_submission_date else None,
        "delivery_terms": rec.delivery_terms,
        "delivery_period": rec.delivery_period,
        "bid_validity": rec.bid_validity,
        "payment_terms": rec.payment_terms,
        "warranty_period": rec.warranty_period,
        "gst_pct": float(rec.gst_pct) if rec.gst_pct is not None else None,
        "remark": rec.remark,
        "remarks": remarks,
        "items": items,
        "attachments": atts,
        "attachments_count": len(atts),
        "status": rec.status or "completed",
        "form_code": "FORM_29_BID_DOC_TECHNO_COMMERCIAL",
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_bid_doc_techno_commercial():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentTechnoCommercialCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    remarks_data = data.pop("remarks", None) or data.get("remark")
    status_val = data.pop("status", None) or raw_payload.get("status") or "completed"
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    rec = BidDocumentTechnoCommercial(**{k: v for k, v in data.items() if hasattr(BidDocumentTechnoCommercial, k)})
    rec.status = status_val

    for it in items_data:
        rec.items.append(BidDocumentTechnoCommercialItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            hsn_sac=it.get("hsn_sac"),
            quantity=it.get("quantity"),
            unit_price=it.get("unit_price"),
            total_amount=it.get("total_amount") or ((float(it.get("unit_price") or 0) * float(it.get("quantity") or 0)) if it.get("unit_price") and it.get("quantity") else None),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "bid_document_techno_commercial", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_29_BID_DOC_TECHNO_COMMERCIAL"],
        default=29,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 29:
        _save_remarks(rec.project_id, 29, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_techno_commercial(rec)
    _sync_step(rec.project_id, "FORM_29_BID_DOC_TECHNO_COMMERCIAL", status_val, serialized)
    return jsonify(serialized), 201


def handle_get_latest_bid_doc_techno_commercial(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    pid = None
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

    # 1. Fetch Tender Title, Tender No. and Tender Issue Date from Techno-Commercial Tender step
    tct_query = TechnoCommercialTender.query
    if pid is not None:
        tct_query = tct_query.filter_by(project_id=pid)
    tct = (
        tct_query.filter(
            TechnoCommercialTender.form_code == "FORM_30_TECHNO_COMMERCIAL_TENDER"
        ).order_by(TechnoCommercialTender.id.desc()).first()
    )
    if not tct:
        tct_fallback_query = TechnoCommercialTender.query
        if pid is not None:
            tct_fallback_query = tct_fallback_query.filter_by(project_id=pid)
        tct = tct_fallback_query.order_by(TechnoCommercialTender.id.desc()).first()

    if not tct and pid is not None:
        b_ste = BidDocumentSte.query.filter_by(project_id=pid).order_by(BidDocumentSte.id.desc()).first()
        if b_ste and (b_ste.tender_title or b_ste.tender_no):
            tct = b_ste

    if pid is None and tct:
        pid = tct.project_id

    # 2. Fetch Requirements data from PQB step
    pqb_query = PreQualificationBid.query
    if pid is not None:
        pqb_query = pqb_query.filter_by(project_id=pid)
    pqb = pqb_query.order_by(PreQualificationBid.id.desc()).first()

    if pid is None and pqb:
        pid = pqb.project_id

    # 3. Fetch commercial terms and saved items from Bid Document Techno-Commercial
    bdtc_query = BidDocumentTechnoCommercial.query
    if pid is not None:
        bdtc_query = bdtc_query.filter_by(project_id=pid)
    bdtc = bdtc_query.order_by(BidDocumentTechnoCommercial.id.desc()).first()

    if not tct and not pqb and not bdtc:
        return _error("NOT_FOUND", "Techno-commercial tender or PQB record not found.", 404)

    tender_title = (tct.tender_title if tct and tct.tender_title else None) or (bdtc.tender_title if bdtc and bdtc.tender_title else None)
    tender_no = (tct.tender_no if tct and tct.tender_no else None) or (bdtc.tender_no if bdtc and bdtc.tender_no else None)
    tender_issue_date = (
        tct.tender_issue_date.isoformat() if (tct and tct.tender_issue_date)
        else (bdtc.tender_issue_date.isoformat() if (bdtc and bdtc.tender_issue_date) else None)
    )

    delivery_terms = None
    payment_terms = None
    warranty_period = None
    gst_pct = None

    if bdtc:
        delivery_terms = bdtc.delivery_terms
        payment_terms = bdtc.payment_terms
        warranty_period = bdtc.warranty_period
        gst_pct = float(bdtc.gst_pct) if bdtc.gst_pct is not None else None
    elif pid is not None:
        b_ste = BidDocumentSte.query.filter_by(project_id=pid).order_by(BidDocumentSte.id.desc()).first()
        if b_ste:
            delivery_terms = b_ste.delivery_terms
            payment_terms = b_ste.payment_terms
            warranty_period = b_ste.warranty_period
            gst_pct = float(b_ste.gst_pct) if b_ste.gst_pct is not None else None

    # Items priority:
    # 1. bdtc.items (items saved in Bid Document Techno-Commercial)
    # 2. pqb.items (requirements from PQB step)
    # 3. tct.items (items from Techno-Commercial Tender step)
    items = []
    if bdtc and bdtc.items:
        for it in bdtc.items:
            items.append({
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "hsn_sac": getattr(it, "hsn_sac", None) or "",
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "unit_price": float(it.unit_price) if getattr(it, "unit_price", None) is not None else None,
                "total_amount": float(it.total_amount) if getattr(it, "total_amount", None) is not None else None,
            })
    elif pqb and pqb.items:
        for it in pqb.items:
            items.append({
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "unit": getattr(it, "unit", None),
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "specifications": getattr(it, "specifications", None),
            })
    elif tct and tct.items:
        for it in tct.items:
            items.append({
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "unit": getattr(it, "unit", None),
                "quantity": float(it.quantity) if it.quantity is not None else None,
            })

    return jsonify({
        "tender_title": tender_title,
        "tender_no": tender_no,
        "tender_issue_date": tender_issue_date,
        "delivery_terms": delivery_terms,
        "gst_pct": gst_pct,
        "payment_terms": payment_terms,
        "warranty_period": warranty_period,
        "items": items,
    }), 200


def handle_get_bid_doc_techno_commercial(rec_id=None):
    if request.args.get("latest") in ("true", "1"):
        return handle_get_latest_bid_doc_techno_commercial()
    if rec_id is not None:
        rec = db.session.get(BidDocumentTechnoCommercial, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"BidDocumentTechnoCommercial {rec_id} not found.", 404)
        return jsonify(_serialize_bid_doc_techno_commercial(rec)), 200

    project_id = request.args.get("project_id", type=int)
    q = BidDocumentTechnoCommercial.query
    if project_id:
        q = q.filter_by(project_id=project_id)

    records = q.order_by(BidDocumentTechnoCommercial.id.desc()).all()
    return jsonify([_serialize_bid_doc_techno_commercial(r) for r in records]), 200


def handle_update_bid_doc_techno_commercial(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(BidDocumentTechnoCommercial, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentTechnoCommercial {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentTechnoCommercialUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    remarks_data = data.pop("remarks", None) if "remarks" in data else data.get("remark")
    status_val = data.pop("status", None) or raw_payload.get("status")
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if status_val:
        rec.status = status_val

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(BidDocumentTechnoCommercialItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                hsn_sac=it.get("hsn_sac"),
                quantity=it.get("quantity"),
                unit_price=it.get("unit_price"),
                total_amount=it.get("total_amount") or ((float(it.get("unit_price") or 0) * float(it.get("quantity") or 0)) if it.get("unit_price") and it.get("quantity") else None),
            ))

    _save_attachments(files, "bid_document_techno_commercial", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_29_BID_DOC_TECHNO_COMMERCIAL"],
        default=29,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 29:
        _save_remarks(rec.project_id, 29, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_techno_commercial(rec)
    _sync_step(rec.project_id, "FORM_29_BID_DOC_TECHNO_COMMERCIAL", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_bid_doc_techno_commercial(rec_id: int):
    rec = db.session.get(BidDocumentTechnoCommercial, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentTechnoCommercial {rec_id} not found.", 404)
    project_id = rec.project_id
    atts = list_attachments(entity_type="bid_document_techno_commercial", entity_id=rec_id)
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
    return jsonify({"success": True, "message": "Bid Document Techno-Commercial deleted successfully."}), 200


# Wire routes to blueprints
for bp in (bid_document_techno_commercial_bp,):
    bp.route("/latest", methods=["GET"])(
        bp.doc(
            security=[{"BearerAuth": []}],
            summary="Get Latest Bid Document Techno-Commercial",
            description="Retrieve tender_title, tender_no, tender_issue_date from Techno-Commercial Tender and items from PQB.",
        )(
            jwt_required()(
                bp.arguments(LatestBidDocumentTechnoCommercialQuerySchema, location="query")(
                    handle_get_latest_bid_doc_techno_commercial
                )
            )
        )
    )
    bp.route("", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_techno_commercial)))
    bp.route("/<int:rec_id>", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_techno_commercial)))
    bp.route("", methods=["POST"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_bid_doc_techno_commercial)))
    bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_bid_doc_techno_commercial)))
    bp.route("/<int:rec_id>", methods=["DELETE"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_bid_doc_techno_commercial)))


# =========================================================================
# 2. FORM_30 / FORM_33: SINGLE TENDER ENQUIRY (STE) / TECHNO-COMMERCIAL TENDER
# =========================================================================
def _serialize_techno_commercial_tender(rec):
    atts = _serialize_attachments("techno_commercial_tender", rec.id)
    if not atts:
        atts = _serialize_attachments("single_tender_enquiry", rec.id)

    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_33_STE"] if (rec.form_code and any(k in rec.form_code.upper() for k in ("33", "STE"))) else ["FORM_30_TECHNO_COMMERCIAL_TENDER"],
        default=30,
    )
    remarks = get_step_remarks_for_response(
        rec.project_id,
        step_num,
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    if not remarks and step_num != 30:
        remarks = get_step_remarks_for_response(
            rec.project_id,
            30,
            fallback_raw=rec.remark,
            entity_id=rec.id,
        )
    if not remarks and step_num != 33:
        remarks = get_step_remarks_for_response(
            rec.project_id,
            33,
            fallback_raw=rec.remark,
            entity_id=rec.id,
        )

    items = [
        {
            "id": it.id,
            "sr_no": it.sr_no,
            "description": it.description,
            "unit": it.unit,
            "quantity": float(it.quantity) if it.quantity is not None else None,
        }
        for it in (rec.items or [])
    ]
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "pqb_no": rec.pqb_no,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "bid_submission_due_date_time": rec.bid_submission_due_date_time.isoformat() if rec.bid_submission_due_date_time else None,
        "bid_opening_date_time": rec.bid_opening_date_time.isoformat() if rec.bid_opening_date_time else None,
        "tender_fee": float(rec.tender_fee) if rec.tender_fee is not None else None,
        "emd": float(rec.emd) if rec.emd is not None else None,
        "tender_validity": rec.tender_validity,
        "remark": rec.remark,
        "remarks": remarks,
        "items": items,
        "attachments": atts,
        "attachments_count": len(atts),
        "status": rec.status or "completed",
        "form_code": rec.form_code or ("FORM_33_STE" if (request and any(k in getattr(request, "path", "") for k in ("single-tender", "ste"))) else "FORM_30_TECHNO_COMMERCIAL_TENDER"),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_techno_commercial_tender():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = TechnoCommercialTenderCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    remarks_data = raw_payload.get("remarks") or data.pop("remarks", None) or data.get("remark") or raw_payload.get("remark")
    data.pop("remarks", None)
    data.pop("remark", None)
    status_val = data.pop("status", None) or raw_payload.get("status") or "completed"
    form_code_val = raw_payload.get("form_code") or data.pop("form_code", None) or ("FORM_30_TECHNO_COMMERCIAL_TENDER" if "techno-commercial" in getattr(request, "path", "") else "FORM_33_STE")
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    rec = TechnoCommercialTender(**{k: v for k, v in data.items() if hasattr(TechnoCommercialTender, k)})
    rec.status = status_val
    rec.form_code = form_code_val

    if not rec.remark and remarks_data:
        if isinstance(remarks_data, list) and remarks_data:
            first_rem = remarks_data[0]
            rec.remark = first_rem.get("remark") if isinstance(first_rem, dict) else str(first_rem)
        elif isinstance(remarks_data, str):
            rec.remark = remarks_data

    for it in items_data:
        rec.items.append(TechnoCommercialTenderItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            unit=it.get("unit"),
            quantity=it.get("quantity"),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "techno_commercial_tender", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_33_STE"] if (rec.form_code and any(k in rec.form_code.upper() for k in ("33", "STE"))) else ["FORM_30_TECHNO_COMMERCIAL_TENDER"],
        default=30,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 30:
        _save_remarks(rec.project_id, 30, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_techno_commercial_tender(rec)
    _sync_step(rec.project_id, form_code_val, status_val, serialized)
    return jsonify(serialized), 201


def handle_get_latest_techno_commercial_tender(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    query = TechnoCommercialTender.query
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

    path = getattr(request, "path", "") if request else ""
    is_tct = not request or "techno-commercial" in path
    if any(k in path for k in ("single-tender", "/ste")):
        query = query.filter(TechnoCommercialTender.form_code == "FORM_33_STE")
    elif "techno-commercial" in path:
        query = query.filter(TechnoCommercialTender.form_code == "FORM_30_TECHNO_COMMERCIAL_TENDER")

    entity_name = "Techno-commercial tender" if is_tct else "Single tender enquiry"
    rec = query.order_by(TechnoCommercialTender.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", f"{entity_name} not found.", 404)

    if is_tct:
        issue_date = None
        if rec.tender_issue_date:
            issue_date = (
                rec.tender_issue_date.isoformat()
                if hasattr(rec.tender_issue_date, "isoformat")
                else str(rec.tender_issue_date)
            )
        return jsonify({
            "tender_no": rec.tender_no,
            "tender_title": rec.tender_title,
            "tender_issue_date": issue_date,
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
        }), 200

    return jsonify(_serialize_techno_commercial_tender(rec)), 200


def handle_get_techno_commercial_tender(rec_id=None):
    if request.args.get("latest") in ("true", "1"):
        return handle_get_latest_techno_commercial_tender()
    if rec_id is not None:
        rec = db.session.get(TechnoCommercialTender, rec_id)
        if not rec:
            step = db.session.get(ProjectStep, rec_id)
            if step and step.project_id:
                rec = TechnoCommercialTender.query.filter_by(project_id=step.project_id).order_by(TechnoCommercialTender.id.desc()).first()
        if not rec:
            return _error("NOT_FOUND", f"TechnoCommercialTender {rec_id} not found.", 404)
        return jsonify(_serialize_techno_commercial_tender(rec)), 200

    project_id = request.args.get("project_id", type=int)
    q = TechnoCommercialTender.query
    if project_id:
        q = q.filter_by(project_id=project_id)







    form_filter = request.args.get("form_code")
    if form_filter:
        q = q.filter(TechnoCommercialTender.form_code == form_filter)
    elif any(k in getattr(request, "path", "") for k in ("single-tender", "/ste")):
        q = q.filter(TechnoCommercialTender.form_code == "FORM_33_STE")
    elif "techno-commercial" in getattr(request, "path", ""):
        q = q.filter(TechnoCommercialTender.form_code == "FORM_30_TECHNO_COMMERCIAL_TENDER")
    records = q.order_by(TechnoCommercialTender.id.desc()).all()
    return jsonify([_serialize_techno_commercial_tender(r) for r in records]), 200


def handle_update_techno_commercial_tender(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(TechnoCommercialTender, rec_id)
    if not rec:
        step = db.session.get(ProjectStep, rec_id)
        if step and step.project_id:
            rec = TechnoCommercialTender.query.filter_by(project_id=step.project_id).order_by(TechnoCommercialTender.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", f"TechnoCommercialTender {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = TechnoCommercialTenderUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    remarks_data = raw_payload.get("remarks") if "remarks" in raw_payload else (data.pop("remarks", None) if "remarks" in data else data.get("remark"))
    data.pop("remarks", None)
    data.pop("remark", None)
    status_val = data.pop("status", None) or raw_payload.get("status")
    form_code_val = raw_payload.get("form_code") or data.pop("form_code", None)
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if status_val:
        rec.status = status_val
    if form_code_val:
        rec.form_code = form_code_val

    if remarks_data:
        if isinstance(remarks_data, list) and remarks_data:
            first_rem = remarks_data[0]
            rec.remark = first_rem.get("remark") if isinstance(first_rem, dict) else str(first_rem)
        elif isinstance(remarks_data, str):
            rec.remark = remarks_data

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(TechnoCommercialTenderItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                unit=it.get("unit"),
                quantity=it.get("quantity"),
            ))

    _save_attachments(files, "techno_commercial_tender", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_33_STE"] if (rec.form_code and any(k in rec.form_code.upper() for k in ("33", "STE"))) else ["FORM_30_TECHNO_COMMERCIAL_TENDER"],
        default=30,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 30:
        _save_remarks(rec.project_id, 30, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_techno_commercial_tender(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_33_STE", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_techno_commercial_tender(rec_id: int):
    rec = db.session.get(TechnoCommercialTender, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"TechnoCommercialTender {rec_id} not found.", 404)
    project_id = rec.project_id
    atts = list_attachments(entity_type="techno_commercial_tender", entity_id=rec_id)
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
    return jsonify({"success": True, "message": "Single Tender Enquiry (STE) deleted successfully."}), 200


# Wire routes to blueprints
techno_commercial_tender_bp.route("/latest", methods=["GET"])(
    techno_commercial_tender_bp.doc(
        security=[{"BearerAuth": []}],
        summary="Get Latest Techno Commercial Tender",
        description="Retrieve tender_no, tender_title and tender_issue_date.",
    )(
        techno_commercial_tender_bp.arguments(LatestTechnoCommercialTenderQuerySchema, location="query")(
            jwt_required()(handle_get_latest_techno_commercial_tender)
        )
    )
)

single_tender_enquiries_bp.route("/latest", methods=["GET"])(
    single_tender_enquiries_bp.doc(
        security=[{"BearerAuth": []}],
        summary="Get Latest Single Tender Enquiry",
        description="Retrieve latest single tender enquiry with all specifications and items.",
    )(
        single_tender_enquiries_bp.arguments(LatestSingleTenderEnquiryQuerySchema, location="query")(
            jwt_required()(handle_get_latest_techno_commercial_tender)
        )
    )
)

for bp in (
    techno_commercial_tender_bp,
    single_tender_enquiries_bp,
):
    bp.route("", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_techno_commercial_tender)))
    bp.route("/<int:rec_id>", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_techno_commercial_tender)))
    bp.route("", methods=["POST"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_techno_commercial_tender)))
    bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_techno_commercial_tender)))
    bp.route("/<int:rec_id>", methods=["DELETE"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_techno_commercial_tender)))


# =========================================================================
# 3. FORM_31_BID_DOC_LTE
# =========================================================================
def _serialize_bid_doc_lte(rec):
    atts = _serialize_attachments("bid_document_lte", rec.id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_31_BID_DOC_LTE"],
        default=31,
    )
    remarks = get_step_remarks_for_response(
        rec.project_id,
        step_num,
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    if not remarks and step_num != 31:
        remarks = get_step_remarks_for_response(
            rec.project_id,
            31,
            fallback_raw=rec.remark,
            entity_id=rec.id,
        )
    items = [
        {
            "id": it.id,
            "sr_no": it.sr_no,
            "description": it.description,
            "hsn_sac": it.hsn_sac,
            "quantity": float(it.quantity) if it.quantity is not None else None,
            "unit_price": float(it.unit_price) if it.unit_price is not None else None,
            "total_amount": float(it.total_amount) if it.total_amount is not None else None,
        }
        for it in (rec.items or [])
    ]
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "customer_name": rec.customer_name,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "closing_date_time": rec.closing_date_time.isoformat() if rec.closing_date_time else None,
        "opening_date_time": rec.opening_date_time.isoformat() if rec.opening_date_time else None,
        "total_no_corrigendum_issued": rec.total_no_corrigendum_issued,
        "bid_submission_date": rec.bid_submission_date.isoformat() if rec.bid_submission_date else None,
        "delivery_terms": rec.delivery_terms,
        "delivery_period": rec.delivery_period,
        "bid_validity": rec.bid_validity,
        "payment_terms": rec.payment_terms,
        "warranty_period": rec.warranty_period,
        "gst_pct": float(rec.gst_pct) if rec.gst_pct is not None else None,
        "remark": rec.remark,
        "remarks": remarks,
        "items": items,
        "attachments": atts,
        "attachments_count": len(atts),
        "status": rec.status or "completed",
        "form_code": "FORM_31_BID_DOC_LTE",
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_bid_doc_lte():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentLteCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    remarks_data = data.pop("remarks", None) or data.get("remark")
    status_val = data.pop("status", None) or raw_payload.get("status") or "completed"
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    rec = BidDocumentLte(**{k: v for k, v in data.items() if hasattr(BidDocumentLte, k)})
    rec.status = status_val

    for it in items_data:
        rec.items.append(BidDocumentLteItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            hsn_sac=it.get("hsn_sac"),
            quantity=it.get("quantity"),
            unit_price=it.get("unit_price"),
            total_amount=it.get("total_amount") or ((float(it.get("unit_price") or 0) * float(it.get("quantity") or 0)) if it.get("unit_price") and it.get("quantity") else None),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "bid_document_lte", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_31_BID_DOC_LTE"],
        default=31,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 31:
        _save_remarks(rec.project_id, 31, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_lte(rec)
    _sync_step(rec.project_id, "FORM_31_BID_DOC_LTE", status_val, serialized)
    return jsonify(serialized), 201


def handle_get_latest_bid_doc_lte(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    query = BidDocumentLte.query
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

    rec = query.order_by(BidDocumentLte.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Bid document LTE not found.", 404)

    return jsonify({
        "delivery_terms": rec.delivery_terms,
        "gst_pct": float(rec.gst_pct) if rec.gst_pct is not None else None,
        "payment_terms": rec.payment_terms,
        "warranty_period": rec.warranty_period,
        "items": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "hsn_sac": it.hsn_sac,
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "unit_price": float(it.unit_price) if it.unit_price is not None else None,
                "total_amount": float(it.total_amount) if it.total_amount is not None else None,
            }
            for it in (rec.items or [])
        ],
    }), 200


def handle_get_bid_doc_lte(rec_id=None):
    if request.args.get("latest") in ("true", "1"):
        return handle_get_latest_bid_doc_lte()
    if rec_id is not None:
        rec = db.session.get(BidDocumentLte, rec_id)
        if not rec:
            step = db.session.get(ProjectStep, rec_id)
            if step and step.project_id:
                rec = BidDocumentLte.query.filter_by(project_id=step.project_id).order_by(BidDocumentLte.id.desc()).first()
        if not rec:
            return _error("NOT_FOUND", f"BidDocumentLte {rec_id} not found.", 404)
        return jsonify(_serialize_bid_doc_lte(rec)), 200

    project_id = request.args.get("project_id", type=int)
    q = BidDocumentLte.query
    if project_id:
        q = q.filter_by(project_id=project_id)







    records = q.order_by(BidDocumentLte.id.desc()).all()
    return jsonify([_serialize_bid_doc_lte(r) for r in records]), 200


def handle_update_bid_doc_lte(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(BidDocumentLte, rec_id)
    if not rec:
        step = db.session.get(ProjectStep, rec_id)
        if step and step.project_id:
            rec = BidDocumentLte.query.filter_by(project_id=step.project_id).order_by(BidDocumentLte.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentLte {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentLteUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    remarks_data = data.pop("remarks", None) if "remarks" in data else data.get("remark")
    status_val = data.pop("status", None) or raw_payload.get("status")
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if status_val:
        rec.status = status_val

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(BidDocumentLteItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                hsn_sac=it.get("hsn_sac"),
                quantity=it.get("quantity"),
                unit_price=it.get("unit_price"),
                total_amount=it.get("total_amount") or ((float(it.get("unit_price") or 0) * float(it.get("quantity") or 0)) if it.get("unit_price") and it.get("quantity") else None),
            ))

    _save_attachments(files, "bid_document_lte", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_31_BID_DOC_LTE"],
        default=31,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 31:
        _save_remarks(rec.project_id, 31, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_lte(rec)
    _sync_step(rec.project_id, "FORM_31_BID_DOC_LTE", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_bid_doc_lte(rec_id: int):
    rec = db.session.get(BidDocumentLte, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentLte {rec_id} not found.", 404)
    project_id = rec.project_id
    atts = list_attachments(entity_type="bid_document_lte", entity_id=rec_id)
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
    return jsonify({"success": True, "message": "Bid Document LTE deleted successfully."}), 200


# Wire routes to blueprints
for bp in (bid_document_lte_bp,):
    bp.route("/latest", methods=["GET"])(
        bp.doc(
            security=[{"BearerAuth": []}],
            summary="Get Latest Bid Document LTE",
            description="Retrieve only delivery_terms, gst_pct, payment_terms, warranty_period, and items for the latest bid document LTE.",
        )(
            bp.arguments(LatestBidDocumentLteQuerySchema, location="query")(
                bp.response(200, LatestBidDocumentLteResponseSchema)(
                    jwt_required()(handle_get_latest_bid_doc_lte)
                )
            )
        )
    )
    bp.route("", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_lte)))
    bp.route("/<int:rec_id>", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_lte)))
    bp.route("", methods=["POST"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_bid_doc_lte)))
    bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_bid_doc_lte)))
    bp.route("/<int:rec_id>", methods=["DELETE"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_bid_doc_lte)))


# =========================================================================
# 4. FORM_34_BID_DOC_STE (BID DOCUMENT FOR SINGLE TENDER ENQUIRY)
# =========================================================================
def _serialize_bid_doc_ste(rec):
    atts = _serialize_attachments("bid_document_ste", rec.id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_34_BID_DOC_STE"],
        default=34,
    )
    remarks = get_step_remarks_for_response(
        rec.project_id,
        step_num,
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    if not remarks and step_num != 34:
        remarks = get_step_remarks_for_response(
            rec.project_id,
            34,
            fallback_raw=rec.remark,
            entity_id=rec.id,
        )
    items = [
        {
            "id": it.id,
            "sr_no": it.sr_no,
            "description": it.description,
            "hsn_sac": it.hsn_sac,
            "quantity": float(it.quantity) if it.quantity is not None else None,
            "unit_price": float(it.unit_price) if it.unit_price is not None else None,
            "total_amount": float(it.total_amount) if it.total_amount is not None else None,
        }
        for it in (rec.items or [])
    ]
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "customer_name": rec.customer_name,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "closing_date_time": rec.closing_date_time.isoformat() if rec.closing_date_time else None,
        "opening_date_time": rec.opening_date_time.isoformat() if rec.opening_date_time else None,
        "total_no_corrigendum_issued": rec.total_no_corrigendum_issued,
        "bid_submission_date": rec.bid_submission_date.isoformat() if rec.bid_submission_date else None,
        "delivery_terms": rec.delivery_terms,
        "delivery_period": rec.delivery_period,
        "bid_validity": rec.bid_validity,
        "payment_terms": rec.payment_terms,
        "warranty_period": rec.warranty_period,
        "gst_pct": float(rec.gst_pct) if rec.gst_pct is not None else None,
        "total_net_amount": float(rec.total_net_amount) if rec.total_net_amount is not None else None,
        "total_gross_amount": float(rec.total_gross_amount) if rec.total_gross_amount is not None else None,
        "gst_amount": float(rec.gst_amount) if rec.gst_amount is not None else None,
        "total_amount": float(rec.total_amount) if rec.total_amount is not None else None,
        "remark": rec.remark,
        "remarks": remarks,
        "items": items,
        "attachments": atts,
        "attachments_count": len(atts),
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_34_BID_DOC_STE",
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_bid_doc_ste():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentSteCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    remarks_data = raw_payload.get("remarks") or data.pop("remarks", None) or data.get("remark") or raw_payload.get("remark")
    data.pop("remarks", None)
    data.pop("remark", None)
    data.pop("form_code", None)
    status_val = data.pop("status", None) or raw_payload.get("status") or "completed"
    form_code_val = raw_payload.get("form_code") or data.pop("form_code", None) or "FORM_34_BID_DOC_STE"
    data.pop("attachments_count", None)

    # Calculate item amounts and auto-calculate totals if not supplied
    calc_net = 0.0
    for it in items_data:
        q = float(it.get("quantity") or 0)
        p = float(it.get("unit_price") or 0)
        tot = float(it.get("total_amount") or (q * p if q and p else 0))
        calc_net += tot

    if data.get("total_net_amount") is None and calc_net > 0:
        data["total_net_amount"] = calc_net

    gst_p = float(data.get("gst_pct") or 0)
    net_val = float(data.get("total_net_amount") or 0)
    if data.get("gst_amount") is None and net_val > 0 and gst_p > 0:
        data["gst_amount"] = round(net_val * gst_p / 100.0, 2)

    gst_val = float(data.get("gst_amount") or 0)
    if data.get("total_gross_amount") is None and net_val > 0:
        data["total_gross_amount"] = round(net_val + gst_val, 2)

    if data.get("total_amount") is None:
        data["total_amount"] = data.get("total_gross_amount") or net_val

    rec = BidDocumentSte(**{k: v for k, v in data.items() if hasattr(BidDocumentSte, k)})
    rec.status = status_val
    rec.form_code = form_code_val

    if not rec.remark and remarks_data:
        if isinstance(remarks_data, list) and remarks_data:
            first_rem = remarks_data[0]
            rec.remark = first_rem.get("remark") if isinstance(first_rem, dict) else str(first_rem)
        elif isinstance(remarks_data, str):
            rec.remark = remarks_data

    for it in items_data:
        q = it.get("quantity")
        p = it.get("unit_price")
        tot = it.get("total_amount")
        if tot is None and p is not None and q is not None:
            tot = float(p) * float(q)
        rec.items.append(BidDocumentSteItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            hsn_sac=it.get("hsn_sac"),
            quantity=q,
            unit_price=p,
            total_amount=tot,
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "bid_document_ste", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_34_BID_DOC_STE"],
        default=34,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 34:
        _save_remarks(rec.project_id, 34, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_ste(rec)
    _sync_step(rec.project_id, form_code_val, status_val, serialized)
    return jsonify(serialized), 201


def handle_get_latest_bid_doc_ste(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    query = BidDocumentSte.query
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

    rec = query.order_by(BidDocumentSte.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Bid document STE not found.", 404)

    return jsonify({
        "delivery_terms": rec.delivery_terms,
        "gst_pct": float(rec.gst_pct) if rec.gst_pct is not None else None,
        "payment_terms": rec.payment_terms,
        "warranty_period": rec.warranty_period,
        "items": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "hsn_sac": it.hsn_sac,
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "unit_price": float(it.unit_price) if it.unit_price is not None else None,
                "total_amount": float(it.total_amount) if it.total_amount is not None else None,
            }
            for it in (rec.items or [])
        ],
    }), 200


def handle_get_bid_doc_ste(rec_id=None):
    if request.args.get("latest") in ("true", "1"):
        return handle_get_latest_bid_doc_ste()
    if rec_id is not None:
        rec = db.session.get(BidDocumentSte, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"BidDocumentSte {rec_id} not found.", 404)
        return jsonify(_serialize_bid_doc_ste(rec)), 200

    project_id = request.args.get("project_id", type=int)
    q = BidDocumentSte.query
    if project_id:
        q = q.filter_by(project_id=project_id)







    records = q.order_by(BidDocumentSte.id.desc()).all()
    return jsonify([_serialize_bid_doc_ste(r) for r in records]), 200


def handle_update_bid_doc_ste(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(BidDocumentSte, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentSte {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentSteUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    remarks_data = raw_payload.get("remarks") if "remarks" in raw_payload else (data.pop("remarks", None) if "remarks" in data else data.get("remark"))
    data.pop("remarks", None)
    data.pop("remark", None)
    status_val = data.pop("status", None) or raw_payload.get("status")
    form_code_val = raw_payload.get("form_code") or data.pop("form_code", None)
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if status_val:
        rec.status = status_val
    if form_code_val:
        rec.form_code = form_code_val

    if remarks_data:
        if isinstance(remarks_data, list) and remarks_data:
            first_rem = remarks_data[0]
            rec.remark = first_rem.get("remark") if isinstance(first_rem, dict) else str(first_rem)
        elif isinstance(remarks_data, str):
            rec.remark = remarks_data

    if items_data is not None:
        rec.items.clear()
        calc_net = 0.0
        for it in items_data:
            q = it.get("quantity")
            p = it.get("unit_price")
            tot = it.get("total_amount")
            if tot is None and p is not None and q is not None:
                tot = float(p) * float(q)
            if tot:
                calc_net += float(tot)
            rec.items.append(BidDocumentSteItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                hsn_sac=it.get("hsn_sac"),
                quantity=q,
                unit_price=p,
                total_amount=tot,
            ))
        if "total_net_amount" not in data and calc_net > 0:
            rec.total_net_amount = calc_net

    _save_attachments(files, "bid_document_ste", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_34_BID_DOC_STE"],
        default=34,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 34:
        _save_remarks(rec.project_id, 34, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_ste(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_34_BID_DOC_STE", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_bid_doc_ste(rec_id: int):
    rec = db.session.get(BidDocumentSte, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentSte {rec_id} not found.", 404)
    project_id = rec.project_id
    atts = list_attachments(entity_type="bid_document_ste", entity_id=rec_id)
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
    return jsonify({"success": True, "message": "Bid Document STE deleted successfully."}), 200


# Wire routes to blueprints
for bp in (bid_document_ste_bp,):
    bp.route("/latest", methods=["GET"])(
        bp.doc(
            security=[{"BearerAuth": []}],
            summary="Get Latest Bid Document STE",
            description="Retrieve only delivery_terms, gst_pct, payment_terms, warranty_period, and items for the latest bid document STE.",
        )(
            bp.arguments(LatestBidDocumentSteQuerySchema, location="query")(
                bp.response(200, LatestBidDocumentSteResponseSchema)(
                    jwt_required()(handle_get_latest_bid_doc_ste)
                )
            )
        )
    )
    bp.route("", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_ste)))
    bp.route("/<int:rec_id>", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_ste)))
    bp.route("", methods=["POST"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_bid_doc_ste)))
    bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_bid_doc_ste)))
    bp.route("/<int:rec_id>", methods=["DELETE"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_bid_doc_ste)))


# =========================================================================
# 5. FORM_35_ICB (INTERNATIONAL COMPETITIVE BIDDING)
# =========================================================================
def _serialize_international_competitive_bidding(rec):
    atts = _serialize_attachments("international_competitive_bidding", rec.id)
    if not atts:
        atts = _serialize_attachments("icb", rec.id)

    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_35_ICB"],
        default=35,
    )
    remarks = get_step_remarks_for_response(
        rec.project_id,
        step_num,
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    if not remarks and step_num != 35:
        remarks = get_step_remarks_for_response(
            rec.project_id,
            35,
            fallback_raw=rec.remark,
            entity_id=rec.id,
        )

    items = [
        {
            "id": it.id,
            "sr_no": it.sr_no,
            "description": it.description,
            "unit": it.unit,
            "quantity": float(it.quantity) if it.quantity is not None else None,
        }
        for it in (rec.items or [])
    ]
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "pqb_no": rec.pqb_no,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "bid_submission_due_date_time": rec.bid_submission_due_date_time.isoformat() if rec.bid_submission_due_date_time else None,
        "bid_opening_date_time": rec.bid_opening_date_time.isoformat() if rec.bid_opening_date_time else None,
        "tender_fee": float(rec.tender_fee) if rec.tender_fee is not None else None,
        "emd": float(rec.emd) if rec.emd is not None else None,
        "tender_validity": rec.tender_validity,
        "remark": rec.remark,
        "remarks": remarks,
        "items": items,
        "attachments": atts,
        "attachments_count": len(atts),
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_35_ICB",
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_international_competitive_bidding():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = InternationalCompetitiveBiddingCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    remarks_data = raw_payload.get("remarks") or data.pop("remarks", None) or data.get("remark") or raw_payload.get("remark")
    data.pop("remarks", None)
    data.pop("remark", None)
    status_val = data.pop("status", None) or raw_payload.get("status") or "completed"
    form_code_val = raw_payload.get("form_code") or data.pop("form_code", None) or "FORM_35_ICB"
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    rec = InternationalCompetitiveBidding(**{k: v for k, v in data.items() if hasattr(InternationalCompetitiveBidding, k)})
    rec.status = status_val
    rec.form_code = form_code_val

    if not rec.remark and remarks_data:
        if isinstance(remarks_data, list) and remarks_data:
            first_rem = remarks_data[0]
            rec.remark = first_rem.get("remark") if isinstance(first_rem, dict) else str(first_rem)
        elif isinstance(remarks_data, str):
            rec.remark = remarks_data

    for it in items_data:
        rec.items.append(InternationalCompetitiveBiddingItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            unit=it.get("unit"),
            quantity=it.get("quantity"),
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "international_competitive_bidding", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_35_ICB"],
        default=35,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 35:
        _save_remarks(rec.project_id, 35, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_international_competitive_bidding(rec)
    _sync_step(rec.project_id, form_code_val, status_val, serialized)
    return jsonify(serialized), 201


def handle_get_latest_international_competitive_bidding(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    query = InternationalCompetitiveBidding.query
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

    rec = query.order_by(InternationalCompetitiveBidding.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "International competitive bidding not found.", 404)

    return jsonify(_serialize_international_competitive_bidding(rec)), 200


def handle_get_international_competitive_bidding(rec_id=None):
    if request.args.get("latest") in ("true", "1"):
        return handle_get_latest_international_competitive_bidding()
    if rec_id is not None:
        rec = db.session.get(InternationalCompetitiveBidding, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"InternationalCompetitiveBidding {rec_id} not found.", 404)
        return jsonify(_serialize_international_competitive_bidding(rec)), 200

    project_id = request.args.get("project_id", type=int)
    q = InternationalCompetitiveBidding.query
    if project_id:
        q = q.filter_by(project_id=project_id)







    records = q.order_by(InternationalCompetitiveBidding.id.desc()).all()
    return jsonify([_serialize_international_competitive_bidding(r) for r in records]), 200


def handle_update_international_competitive_bidding(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(InternationalCompetitiveBidding, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"InternationalCompetitiveBidding {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = InternationalCompetitiveBiddingUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    remarks_data = raw_payload.get("remarks") if "remarks" in raw_payload else (data.pop("remarks", None) if "remarks" in data else data.get("remark"))
    data.pop("remarks", None)
    data.pop("remark", None)
    status_val = data.pop("status", None) or raw_payload.get("status")
    form_code_val = raw_payload.get("form_code") or data.pop("form_code", None)
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if status_val:
        rec.status = status_val
    if form_code_val:
        rec.form_code = form_code_val

    if remarks_data:
        if isinstance(remarks_data, list) and remarks_data:
            first_rem = remarks_data[0]
            rec.remark = first_rem.get("remark") if isinstance(first_rem, dict) else str(first_rem)
        elif isinstance(remarks_data, str):
            rec.remark = remarks_data

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(InternationalCompetitiveBiddingItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                unit=it.get("unit"),
                quantity=it.get("quantity"),
            ))

    _save_attachments(files, "international_competitive_bidding", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_35_ICB"],
        default=35,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 35:
        _save_remarks(rec.project_id, 35, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_international_competitive_bidding(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_35_ICB", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_international_competitive_bidding(rec_id: int):
    rec = db.session.get(InternationalCompetitiveBidding, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"InternationalCompetitiveBidding {rec_id} not found.", 404)
    project_id = rec.project_id
    atts = list_attachments(entity_type="international_competitive_bidding", entity_id=rec_id)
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
    return jsonify({"success": True, "message": "International Competitive Bidding deleted successfully."}), 200


# Wire routes to ICB blueprints
for bp in (international_competitive_biddings_bp,):
    bp.route("/latest", methods=["GET"])(
        bp.doc(
            security=[{"BearerAuth": []}],
            summary="Get Latest International Competitive Bidding (ICB)",
            description="Retrieve latest international competitive bidding with all specifications and items.",
        )(
            bp.arguments(LatestInternationalCompetitiveBiddingQuerySchema, location="query")(
                jwt_required()(handle_get_latest_international_competitive_bidding)
            )
        )
    )
    bp.route("", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_international_competitive_bidding)))
    bp.route("/<int:rec_id>", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_international_competitive_bidding)))
    bp.route("", methods=["POST"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_international_competitive_bidding)))
    bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_international_competitive_bidding)))
    bp.route("/<int:rec_id>", methods=["DELETE"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_international_competitive_bidding)))


# =========================================================================
# 6. FORM_36_BID_DOC_ICB (BID DOCUMENT FOR ICB)
# =========================================================================
def _serialize_bid_doc_icb(rec):
    atts = _serialize_attachments("bid_document_icb", rec.id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_36_BID_DOC_ICB"],
        default=36,
    )
    remarks = get_step_remarks_for_response(
        rec.project_id,
        step_num,
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    if not remarks and step_num != 36:
        remarks = get_step_remarks_for_response(
            rec.project_id,
            36,
            fallback_raw=rec.remark,
            entity_id=rec.id,
        )
    items = [
        {
            "id": it.id,
            "sr_no": it.sr_no,
            "description": it.description,
            "hsn_sac": it.hsn_sac,
            "quantity": float(it.quantity) if it.quantity is not None else None,
            "unit_price": float(it.unit_price) if it.unit_price is not None else None,
            "total_amount": float(it.total_amount) if it.total_amount is not None else None,
        }
        for it in (rec.items or [])
    ]
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "customer_name": rec.customer_name,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "closing_date_time": rec.closing_date_time.isoformat() if rec.closing_date_time else None,
        "opening_date_time": rec.opening_date_time.isoformat() if rec.opening_date_time else None,
        "total_no_corrigendum_issued": rec.total_no_corrigendum_issued,
        "bid_submission_date": rec.bid_submission_date.isoformat() if rec.bid_submission_date else None,
        "delivery_terms": rec.delivery_terms,
        "delivery_period": rec.delivery_period,
        "bid_validity": rec.bid_validity,
        "payment_terms": rec.payment_terms,
        "warranty_period": rec.warranty_period,
        "gst_pct": float(rec.gst_pct) if rec.gst_pct is not None else None,
        "total_net_amount": float(rec.total_net_amount) if rec.total_net_amount is not None else None,
        "total_gross_amount": float(rec.total_gross_amount) if rec.total_gross_amount is not None else None,
        "gst_amount": float(rec.gst_amount) if rec.gst_amount is not None else None,
        "total_amount": float(rec.total_amount) if rec.total_amount is not None else None,
        "remark": rec.remark,
        "remarks": remarks,
        "items": items,
        "attachments": atts,
        "attachments_count": len(atts),
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_36_BID_DOC_ICB",
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_bid_doc_icb():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentIcbCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    remarks_data = raw_payload.get("remarks") or data.pop("remarks", None) or data.get("remark") or raw_payload.get("remark")
    data.pop("remarks", None)
    data.pop("remark", None)
    data.pop("form_code", None)
    status_val = data.pop("status", None) or raw_payload.get("status") or "completed"
    form_code_val = raw_payload.get("form_code") or data.pop("form_code", None) or "FORM_36_BID_DOC_ICB"
    data.pop("attachments_count", None)

    # Calculate item amounts and auto-calculate totals if not supplied
    calc_net = 0.0
    for it in items_data:
        q = float(it.get("quantity") or 0)
        p = float(it.get("unit_price") or 0)
        tot = float(it.get("total_amount") or (q * p if q and p else 0))
        calc_net += tot

    if data.get("total_net_amount") is None and calc_net > 0:
        data["total_net_amount"] = calc_net

    gst_p = float(data.get("gst_pct") or 0)
    net_val = float(data.get("total_net_amount") or 0)
    if data.get("gst_amount") is None and net_val > 0 and gst_p > 0:
        data["gst_amount"] = round(net_val * gst_p / 100.0, 2)

    gst_val = float(data.get("gst_amount") or 0)
    if data.get("total_gross_amount") is None and net_val > 0:
        data["total_gross_amount"] = round(net_val + gst_val, 2)

    if data.get("total_amount") is None:
        data["total_amount"] = data.get("total_gross_amount") or net_val

    rec = BidDocumentIcb(**{k: v for k, v in data.items() if hasattr(BidDocumentIcb, k)})
    rec.status = status_val
    rec.form_code = form_code_val

    if not rec.remark and remarks_data:
        if isinstance(remarks_data, list) and remarks_data:
            first_rem = remarks_data[0]
            rec.remark = first_rem.get("remark") if isinstance(first_rem, dict) else str(first_rem)
        elif isinstance(remarks_data, str):
            rec.remark = remarks_data

    for it in items_data:
        q = it.get("quantity")
        p = it.get("unit_price")
        tot = it.get("total_amount")
        if tot is None and p is not None and q is not None:
            tot = float(p) * float(q)
        rec.items.append(BidDocumentIcbItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            hsn_sac=it.get("hsn_sac"),
            quantity=q,
            unit_price=p,
            total_amount=tot,
        ))

    db.session.add(rec)
    db.session.flush()

    _save_attachments(files, "bid_document_icb", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_36_BID_DOC_ICB"],
        default=36,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 36:
        _save_remarks(rec.project_id, 36, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_icb(rec)
    _sync_step(rec.project_id, form_code_val, status_val, serialized)
    return jsonify(serialized), 201


def handle_get_latest_bid_doc_icb(args=None):
    if args is None:
        args = {}
    project_id = (
        args.get("project_id")
        or request.args.get("project_id")
        or request.args.get("projectId")
    )
    query = BidDocumentIcb.query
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

    rec = query.order_by(BidDocumentIcb.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Bid document ICB not found.", 404)

    items = [
        {
            "id": it.id,
            "sr_no": it.sr_no,
            "description": it.description,
            "hsn_sac": it.hsn_sac,
            "quantity": float(it.quantity) if it.quantity is not None else None,
            "unit_price": float(it.unit_price) if it.unit_price is not None else None,
            "total_amount": float(it.total_amount) if it.total_amount is not None else None,
        }
        for it in (rec.items or [])
    ]
    return jsonify({
        "delivery_terms": rec.delivery_terms,
        "gst_pct": float(rec.gst_pct) if rec.gst_pct is not None else None,
        "payment_terms": rec.payment_terms,
        "warranty_period": rec.warranty_period,
        "items": items,
    }), 200


def handle_get_bid_doc_icb(rec_id=None):
    if request.args.get("latest") in ("true", "1"):
        return handle_get_latest_bid_doc_icb()
    if rec_id is not None:
        rec = db.session.get(BidDocumentIcb, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"BidDocumentIcb {rec_id} not found.", 404)
        return jsonify(_serialize_bid_doc_icb(rec)), 200

    project_id = request.args.get("project_id", type=int)
    q = BidDocumentIcb.query
    if project_id:
        q = q.filter_by(project_id=project_id)







    records = q.order_by(BidDocumentIcb.id.desc()).all()
    return jsonify([_serialize_bid_doc_icb(r) for r in records]), 200


def handle_update_bid_doc_icb(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(BidDocumentIcb, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentIcb {rec_id} not found.", 404)

    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentIcbUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    remarks_data = raw_payload.get("remarks") if "remarks" in raw_payload else (data.pop("remarks", None) if "remarks" in data else data.get("remark"))
    data.pop("remarks", None)
    data.pop("remark", None)
    status_val = data.pop("status", None) or raw_payload.get("status")
    form_code_val = raw_payload.get("form_code") or data.pop("form_code", None)
    data.pop("attachments_count", None)
    data.pop("form_code", None)

    for k, v in data.items():
        if hasattr(rec, k):
            setattr(rec, k, v)
    if status_val:
        rec.status = status_val
    if form_code_val:
        rec.form_code = form_code_val

    if remarks_data:
        if isinstance(remarks_data, list) and remarks_data:
            first_rem = remarks_data[0]
            rec.remark = first_rem.get("remark") if isinstance(first_rem, dict) else str(first_rem)
        elif isinstance(remarks_data, str):
            rec.remark = remarks_data

    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            q = it.get("quantity")
            p = it.get("unit_price")
            tot = it.get("total_amount")
            if tot is None and p is not None and q is not None:
                tot = float(p) * float(q)
            rec.items.append(BidDocumentIcbItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                hsn_sac=it.get("hsn_sac"),
                quantity=q,
                unit_price=p,
                total_amount=tot,
            ))

    _save_attachments(files, "bid_document_icb", rec.id, user_id)
    step_num = _get_step_num_for_form(
        rec.project_id,
        ["FORM_36_BID_DOC_ICB"],
        default=36,
    )
    _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
    if step_num != 36:
        _save_remarks(rec.project_id, 36, rec.id, remarks_data, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_icb(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_36_BID_DOC_ICB", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_bid_doc_icb(rec_id: int):
    rec = db.session.get(BidDocumentIcb, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentIcb {rec_id} not found.", 404)
    project_id = rec.project_id
    atts = list_attachments(entity_type="bid_document_icb", entity_id=rec_id)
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
    return jsonify({"success": True, "message": "Bid Document ICB deleted successfully."}), 200


# Wire routes to Bid Document ICB blueprints
for bp in (bid_document_icb_bp,):
    bp.route("/latest", methods=["GET"])(
        bp.doc(
            security=[{"BearerAuth": []}],
            summary="Get Latest Bid Document ICB",
            description="Retrieve only items for the latest bid document ICB.",
        )(
            bp.arguments(LatestBidDocumentIcbQuerySchema, location="query")(
                jwt_required()(handle_get_latest_bid_doc_icb)
            )
        )
    )
    bp.route("", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_icb)))
    bp.route("/<int:rec_id>", methods=["GET"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_icb)))
    bp.route("", methods=["POST"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_bid_doc_icb)))
    bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_bid_doc_icb)))
    bp.route("/<int:rec_id>", methods=["DELETE"])(bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_bid_doc_icb)))


# =========================================================================
# 7. GLOBAL TENDER ENQUIRY (FORM_37_GTE)
# =========================================================================
def _serialize_global_tender_enquiry(rec: GlobalTenderEnquiry) -> dict:
    atts = _serialize_attachments("global_tender_enquiry", rec.id)
    remarks = get_step_remarks_for_response(
        rec.project_id,
        _get_step_num_for_form(rec.project_id, ["FORM_37_GTE"], default=37),
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "customer_name": rec.customer_name,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "closing_date_time": rec.closing_date_time.isoformat() if rec.closing_date_time else None,
        "opening_date_time": rec.opening_date_time.isoformat() if rec.opening_date_time else None,
        "tender_fee": float(rec.tender_fee) if rec.tender_fee is not None else None,
        "emd": float(rec.emd) if rec.emd is not None else None,
        "mode_of_submission": rec.mode_of_submission,
        "validity": rec.validity,
        "delivery_terms": rec.delivery_terms,
        "delivery_period": rec.delivery_period,
        "payment_terms": rec.payment_terms,
        "warranty_period": rec.warranty_period,
        "currency": rec.currency,
        "remark": rec.remark,
        "remarks": remarks,
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_37_GTE",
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
        "attachments": atts,
        "attachments_count": len(atts),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def _apply_remarks_and_attachments(rec, files, raw_payload, data, entity_type: str, form_code: str, default_step: int, user_id: int):
    has_remarks_key = (
        "remarks" in raw_payload
        or "remarks" in data
        or "remark" in raw_payload
        or "remark" in data
    )
    remarks_data = (
        raw_payload.get("remarks")
        if "remarks" in raw_payload
        else (data.pop("remarks", None) if "remarks" in data else (raw_payload.get("remark") if "remark" in raw_payload else data.get("remark")))
    )
    if has_remarks_key:
        if isinstance(remarks_data, list) and remarks_data:
            first_rem = remarks_data[0]
            rec.remark = first_rem.get("remark") if isinstance(first_rem, dict) else str(first_rem)
        elif isinstance(remarks_data, str) and remarks_data.strip():
            rec.remark = remarks_data.strip()
        else:
            rec.remark = None
            remarks_data = []
    _save_attachments(files, entity_type, rec.id, user_id)
    if has_remarks_key:
        step_num = _get_step_num_for_form(rec.project_id, [form_code], default=default_step)
        _save_remarks(rec.project_id, step_num, rec.id, remarks_data, user_id)
        if step_num != default_step:
            _save_remarks(rec.project_id, default_step, rec.id, remarks_data, user_id)


def handle_create_gte():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = GlobalTenderEnquiryCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    data.pop("remarks", None)
    data.pop("attachments_count", None)
    form_code_val = data.pop("form_code", None) or "FORM_37_GTE"
    status_val = data.pop("status", None) or "completed"

    rec = GlobalTenderEnquiry(
        **{k: v for k, v in data.items() if hasattr(GlobalTenderEnquiry, k)},
        form_code=form_code_val,
        status=status_val,
    )
    for it in items_data:
        rec.items.append(GlobalTenderEnquiryItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            unit=it.get("unit"),
            quantity=it.get("quantity"),
        ))

    db.session.add(rec)
    db.session.flush()
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "global_tender_enquiry", "FORM_37_GTE", 37, user_id)
    db.session.commit()

    serialized = _serialize_global_tender_enquiry(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_37_GTE", rec.status, serialized)
    return jsonify(serialized), 201


def handle_get_gte(rec_id=None):
    if rec_id is not None:
        rec = db.session.get(GlobalTenderEnquiry, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"GlobalTenderEnquiry {rec_id} not found.", 404)
        return jsonify(_serialize_global_tender_enquiry(rec)), 200
    project_id = request.args.get("project_id", type=int)
    q = GlobalTenderEnquiry.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    records = q.order_by(GlobalTenderEnquiry.id.desc()).all()
    return jsonify([_serialize_global_tender_enquiry(r) for r in records]), 200


def handle_get_latest_gte():
    project_id = request.args.get("project_id", type=int)
    q = GlobalTenderEnquiry.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    rec = q.order_by(GlobalTenderEnquiry.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Global tender enquiry not found.", 404)
    return jsonify(_serialize_global_tender_enquiry(rec)), 200


def handle_update_gte(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(GlobalTenderEnquiry, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"GlobalTenderEnquiry {rec_id} not found.", 404)
    try:
        raw_payload, files = _extract_payload_and_files()
        data = GlobalTenderEnquiryUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    data.pop("attachments_count", None)
    for k, v in data.items():
        if k not in ("remarks", "remark") and hasattr(rec, k):
            setattr(rec, k, v)
    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(GlobalTenderEnquiryItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                unit=it.get("unit"),
                quantity=it.get("quantity"),
            ))
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "global_tender_enquiry", "FORM_37_GTE", 37, user_id)
    db.session.commit()
    serialized = _serialize_global_tender_enquiry(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_37_GTE", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_gte(rec_id: int):
    rec = db.session.get(GlobalTenderEnquiry, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"GlobalTenderEnquiry {rec_id} not found.", 404)
    project_id = rec.project_id
    for a in list_attachments(entity_type="global_tender_enquiry", entity_id=rec_id):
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
    return jsonify({"success": True, "message": "Global Tender Enquiry deleted successfully."}), 200


global_tender_enquiries_bp.route("/latest", methods=["GET"])(global_tender_enquiries_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_latest_gte)))
global_tender_enquiries_bp.route("", methods=["GET"])(global_tender_enquiries_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_gte)))
global_tender_enquiries_bp.route("/<int:rec_id>", methods=["GET"])(global_tender_enquiries_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_gte)))
global_tender_enquiries_bp.route("", methods=["POST"])(global_tender_enquiries_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_gte)))
global_tender_enquiries_bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(global_tender_enquiries_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_gte)))
global_tender_enquiries_bp.route("/<int:rec_id>", methods=["DELETE"])(global_tender_enquiries_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_gte)))


# =========================================================================
# 8. BID DOCUMENT GTE (FORM_38_BID_DOC_GTE)
# =========================================================================
def _serialize_bid_doc_gte(rec: BidDocumentGte) -> dict:
    atts = _serialize_attachments("bid_document_gte", rec.id)
    remarks = get_step_remarks_for_response(
        rec.project_id,
        _get_step_num_for_form(rec.project_id, ["FORM_38_BID_DOC_GTE"], default=38),
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "customer_name": rec.customer_name,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "closing_date_time": rec.closing_date_time.isoformat() if rec.closing_date_time else None,
        "opening_date_time": rec.opening_date_time.isoformat() if rec.opening_date_time else None,
        "total_no_corrigendum_issued": rec.total_no_corrigendum_issued,
        "bid_submission_date": rec.bid_submission_date.isoformat() if rec.bid_submission_date else None,
        "delivery_terms": rec.delivery_terms,
        "delivery_period": rec.delivery_period,
        "bid_validity": rec.bid_validity,
        "payment_terms": rec.payment_terms,
        "warranty_period": rec.warranty_period,
        "gst_pct": float(rec.gst_pct) if rec.gst_pct is not None else None,
        "currency": rec.currency,
        "total_net_amount": float(rec.total_net_amount) if rec.total_net_amount is not None else None,
        "total_gross_amount": float(rec.total_gross_amount) if rec.total_gross_amount is not None else None,
        "gst_amount": float(rec.gst_amount) if rec.gst_amount is not None else None,
        "total_amount": float(rec.total_amount) if rec.total_amount is not None else None,
        "remark": rec.remark,
        "remarks": remarks,
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_38_BID_DOC_GTE",
        "items": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "hsn_sac": it.hsn_sac,
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "unit_price": float(it.unit_price) if it.unit_price is not None else None,
                "total_amount": float(it.total_amount) if it.total_amount is not None else None,
            }
            for it in (rec.items or [])
        ],
        "attachments": atts,
        "attachments_count": len(atts),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_bid_doc_gte():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentGteCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    data.pop("remarks", None)
    data.pop("attachments_count", None)
    form_code_val = data.pop("form_code", None) or "FORM_38_BID_DOC_GTE"
    status_val = data.pop("status", None) or "completed"

    rec = BidDocumentGte(
        **{k: v for k, v in data.items() if hasattr(BidDocumentGte, k)},
        form_code=form_code_val,
        status=status_val,
    )
    for it in items_data:
        rec.items.append(BidDocumentGteItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            hsn_sac=it.get("hsn_sac"),
            quantity=it.get("quantity"),
            unit_price=it.get("unit_price"),
            total_amount=it.get("total_amount"),
        ))

    db.session.add(rec)
    db.session.flush()
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "bid_document_gte", "FORM_38_BID_DOC_GTE", 38, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_gte(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_38_BID_DOC_GTE", rec.status, serialized)
    return jsonify(serialized), 201


def handle_get_bid_doc_gte(rec_id=None):
    if rec_id is not None:
        rec = db.session.get(BidDocumentGte, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"BidDocumentGte {rec_id} not found.", 404)
        return jsonify(_serialize_bid_doc_gte(rec)), 200
    project_id = request.args.get("project_id", type=int)
    q = BidDocumentGte.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    records = q.order_by(BidDocumentGte.id.desc()).all()
    return jsonify([_serialize_bid_doc_gte(r) for r in records]), 200


def handle_get_latest_bid_doc_gte():
    project_id = request.args.get("project_id", type=int)
    q = BidDocumentGte.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    rec = q.order_by(BidDocumentGte.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Bid document GTE not found.", 404)
    return jsonify(_serialize_bid_doc_gte(rec)), 200


def handle_update_bid_doc_gte(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(BidDocumentGte, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentGte {rec_id} not found.", 404)
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentGteUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    data.pop("attachments_count", None)
    for k, v in data.items():
        if k not in ("remarks", "remark") and hasattr(rec, k):
            setattr(rec, k, v)
    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(BidDocumentGteItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                hsn_sac=it.get("hsn_sac"),
                quantity=it.get("quantity"),
                unit_price=it.get("unit_price"),
                total_amount=it.get("total_amount"),
            ))
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "bid_document_gte", "FORM_38_BID_DOC_GTE", 38, user_id)
    db.session.commit()
    serialized = _serialize_bid_doc_gte(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_38_BID_DOC_GTE", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_bid_doc_gte(rec_id: int):
    rec = db.session.get(BidDocumentGte, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentGte {rec_id} not found.", 404)
    project_id = rec.project_id
    for a in list_attachments(entity_type="bid_document_gte", entity_id=rec_id):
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
    return jsonify({"success": True, "message": "Bid Document GTE deleted successfully."}), 200


bid_document_gte_bp.route("/latest", methods=["GET"])(bid_document_gte_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_latest_bid_doc_gte)))
bid_document_gte_bp.route("", methods=["GET"])(bid_document_gte_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_gte)))
bid_document_gte_bp.route("/<int:rec_id>", methods=["GET"])(bid_document_gte_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_gte)))
bid_document_gte_bp.route("", methods=["POST"])(bid_document_gte_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_bid_doc_gte)))
bid_document_gte_bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bid_document_gte_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_bid_doc_gte)))
bid_document_gte_bp.route("/<int:rec_id>", methods=["DELETE"])(bid_document_gte_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_bid_doc_gte)))


# =========================================================================
# 9. BID DOCUMENT EOI (FORM_39_BID_DOC_EOI)
# =========================================================================
def _serialize_bid_doc_eoi(rec: BidDocumentEoi) -> dict:
    atts = _serialize_attachments("bid_document_eoi", rec.id)
    remarks = get_step_remarks_for_response(
        rec.project_id,
        _get_step_num_for_form(rec.project_id, ["FORM_39_BID_DOC_EOI"], default=39),
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "eoi_title": rec.eoi_title,
        "eoi_no": rec.eoi_no,
        "eoi_date": rec.eoi_date.isoformat() if rec.eoi_date else None,
        "eoi_closing_date_time": rec.eoi_closing_date_time.isoformat() if rec.eoi_closing_date_time else None,
        "eoi_opening_date_time": rec.eoi_opening_date_time.isoformat() if rec.eoi_opening_date_time else None,
        "total_no_corrigendum_issued": rec.total_no_corrigendum_issued,
        "bid_submission_date": rec.bid_submission_date.isoformat() if rec.bid_submission_date else None,
        "currency": rec.currency,
        "total_net_amount": float(rec.total_net_amount) if rec.total_net_amount is not None else None,
        "total_gross_amount": float(rec.total_gross_amount) if rec.total_gross_amount is not None else None,
        "total_amount": float(rec.total_amount) if rec.total_amount is not None else None,
        "remark": rec.remark,
        "remarks": remarks,
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_39_BID_DOC_EOI",
        "items": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "hsn_sac": it.hsn_sac,
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "unit_price": float(it.unit_price) if it.unit_price is not None else None,
                "total_amount": float(it.total_amount) if it.total_amount is not None else None,
            }
            for it in (rec.items or [])
        ],
        "attachments": atts,
        "attachments_count": len(atts),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_bid_doc_eoi():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentEoiCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    data.pop("remarks", None)
    data.pop("attachments_count", None)
    form_code_val = data.pop("form_code", None) or "FORM_39_BID_DOC_EOI"
    status_val = data.pop("status", None) or "completed"

    rec = BidDocumentEoi(
        **{k: v for k, v in data.items() if hasattr(BidDocumentEoi, k)},
        form_code=form_code_val,
        status=status_val,
    )
    for it in items_data:
        rec.items.append(BidDocumentEoiItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            hsn_sac=it.get("hsn_sac"),
            quantity=it.get("quantity"),
            unit_price=it.get("unit_price"),
            total_amount=it.get("total_amount"),
        ))

    db.session.add(rec)
    db.session.flush()
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "bid_document_eoi", "FORM_39_BID_DOC_EOI", 39, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_eoi(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_39_BID_DOC_EOI", rec.status, serialized)
    return jsonify(serialized), 201


def handle_get_bid_doc_eoi(rec_id=None):
    if rec_id is not None:
        rec = db.session.get(BidDocumentEoi, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"BidDocumentEoi {rec_id} not found.", 404)
        return jsonify(_serialize_bid_doc_eoi(rec)), 200
    project_id = request.args.get("project_id", type=int)
    q = BidDocumentEoi.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    records = q.order_by(BidDocumentEoi.id.desc()).all()
    return jsonify([_serialize_bid_doc_eoi(r) for r in records]), 200


def handle_get_latest_bid_doc_eoi():
    project_id = request.args.get("project_id", type=int)
    q = BidDocumentEoi.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    rec = q.order_by(BidDocumentEoi.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Bid document EOI not found.", 404)
    return jsonify(_serialize_bid_doc_eoi(rec)), 200


def handle_update_bid_doc_eoi(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(BidDocumentEoi, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentEoi {rec_id} not found.", 404)
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentEoiUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    data.pop("attachments_count", None)
    for k, v in data.items():
        if k not in ("remarks", "remark") and hasattr(rec, k):
            setattr(rec, k, v)
    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(BidDocumentEoiItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                hsn_sac=it.get("hsn_sac"),
                quantity=it.get("quantity"),
                unit_price=it.get("unit_price"),
                total_amount=it.get("total_amount"),
            ))
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "bid_document_eoi", "FORM_39_BID_DOC_EOI", 39, user_id)
    db.session.commit()
    serialized = _serialize_bid_doc_eoi(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_39_BID_DOC_EOI", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_bid_doc_eoi(rec_id: int):
    rec = db.session.get(BidDocumentEoi, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentEoi {rec_id} not found.", 404)
    project_id = rec.project_id
    for a in list_attachments(entity_type="bid_document_eoi", entity_id=rec_id):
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
    return jsonify({"success": True, "message": "Bid Document EOI deleted successfully."}), 200


bid_document_eoi_bp.route("/latest", methods=["GET"])(bid_document_eoi_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_latest_bid_doc_eoi)))
bid_document_eoi_bp.route("", methods=["GET"])(bid_document_eoi_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_eoi)))
bid_document_eoi_bp.route("/<int:rec_id>", methods=["GET"])(bid_document_eoi_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_eoi)))
bid_document_eoi_bp.route("", methods=["POST"])(bid_document_eoi_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_bid_doc_eoi)))
bid_document_eoi_bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bid_document_eoi_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_bid_doc_eoi)))
bid_document_eoi_bp.route("/<int:rec_id>", methods=["DELETE"])(bid_document_eoi_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_bid_doc_eoi)))


# =========================================================================
# 10. E-TENDER (FORM_40_E_TENDER)
# =========================================================================
def _serialize_e_tender(rec: ETender) -> dict:
    atts = _serialize_attachments("e_tender", rec.id)
    remarks = get_step_remarks_for_response(
        rec.project_id,
        _get_step_num_for_form(rec.project_id, ["FORM_40_E_TENDER"], default=40),
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "closing_date_time": rec.closing_date_time.isoformat() if rec.closing_date_time else None,
        "opening_date_time": rec.opening_date_time.isoformat() if rec.opening_date_time else None,
        "tender_fee": float(rec.tender_fee) if rec.tender_fee is not None else None,
        "emd": float(rec.emd) if rec.emd is not None else None,
        "currency": rec.currency,
        "supply_location": rec.supply_location,
        "remark": rec.remark,
        "remarks": remarks,
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_40_E_TENDER",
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
        "attachments": atts,
        "attachments_count": len(atts),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_e_tender():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = ETenderCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    data.pop("remarks", None)
    data.pop("attachments_count", None)
    form_code_val = data.pop("form_code", None) or "FORM_40_E_TENDER"
    status_val = data.pop("status", None) or "completed"

    rec = ETender(
        **{k: v for k, v in data.items() if hasattr(ETender, k)},
        form_code=form_code_val,
        status=status_val,
    )
    for it in items_data:
        rec.items.append(ETenderItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            unit=it.get("unit"),
            quantity=it.get("quantity"),
        ))

    db.session.add(rec)
    db.session.flush()
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "e_tender", "FORM_40_E_TENDER", 40, user_id)
    db.session.commit()

    serialized = _serialize_e_tender(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_40_E_TENDER", rec.status, serialized)
    return jsonify(serialized), 201


def handle_get_e_tender(rec_id=None):
    if rec_id is not None:
        rec = db.session.get(ETender, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"ETender {rec_id} not found.", 404)
        return jsonify(_serialize_e_tender(rec)), 200
    project_id = request.args.get("project_id", type=int)
    q = ETender.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    records = q.order_by(ETender.id.desc()).all()
    return jsonify([_serialize_e_tender(r) for r in records]), 200


def handle_get_latest_e_tender():
    project_id = request.args.get("project_id", type=int)
    q = ETender.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    rec = q.order_by(ETender.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "E-Tender not found.", 404)
    return jsonify(_serialize_e_tender(rec)), 200


def handle_update_e_tender(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(ETender, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ETender {rec_id} not found.", 404)
    try:
        raw_payload, files = _extract_payload_and_files()
        data = ETenderUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    data.pop("attachments_count", None)
    for k, v in data.items():
        if k not in ("remarks", "remark") and hasattr(rec, k):
            setattr(rec, k, v)
    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(ETenderItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                unit=it.get("unit"),
                quantity=it.get("quantity"),
            ))
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "e_tender", "FORM_40_E_TENDER", 40, user_id)
    db.session.commit()
    serialized = _serialize_e_tender(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_40_E_TENDER", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_e_tender(rec_id: int):
    rec = db.session.get(ETender, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ETender {rec_id} not found.", 404)
    project_id = rec.project_id
    for a in list_attachments(entity_type="e_tender", entity_id=rec_id):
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
    return jsonify({"success": True, "message": "E-Tender deleted successfully."}), 200


e_tenders_bp.route("/latest", methods=["GET"])(e_tenders_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_latest_e_tender)))
e_tenders_bp.route("", methods=["GET"])(e_tenders_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_e_tender)))
e_tenders_bp.route("/<int:rec_id>", methods=["GET"])(e_tenders_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_e_tender)))
e_tenders_bp.route("", methods=["POST"])(e_tenders_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_e_tender)))
e_tenders_bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(e_tenders_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_e_tender)))
e_tenders_bp.route("/<int:rec_id>", methods=["DELETE"])(e_tenders_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_e_tender)))


# =========================================================================
# 11. BID DOCUMENT E-TENDER (FORM_41_BID_DOC_E_TENDER)
# =========================================================================
def _serialize_bid_doc_e_tender(rec: BidDocumentETender) -> dict:
    atts = _serialize_attachments("bid_document_e_tender", rec.id)
    remarks = get_step_remarks_for_response(
        rec.project_id,
        _get_step_num_for_form(rec.project_id, ["FORM_41_BID_DOC_E_TENDER"], default=41),
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "tender_title": rec.tender_title,
        "tender_no": rec.tender_no,
        "tender_issue_date": rec.tender_issue_date.isoformat() if rec.tender_issue_date else None,
        "closing_date_time": rec.closing_date_time.isoformat() if rec.closing_date_time else None,
        "opening_date_time": rec.opening_date_time.isoformat() if rec.opening_date_time else None,
        "bid_submission_date": rec.bid_submission_date.isoformat() if rec.bid_submission_date else None,
        "corrigendum_issued": rec.corrigendum_issued,
        "tender_fee": float(rec.tender_fee) if rec.tender_fee is not None else None,
        "emd": float(rec.emd) if rec.emd is not None else None,
        "currency": rec.currency,
        "supply_location": rec.supply_location,
        "gst_pct": float(rec.gst_pct) if rec.gst_pct is not None else None,
        "total_net_amount": float(rec.total_net_amount) if rec.total_net_amount is not None else None,
        "total_gross_amount": float(rec.total_gross_amount) if rec.total_gross_amount is not None else None,
        "gst_amount": float(rec.gst_amount) if rec.gst_amount is not None else None,
        "total_amount": float(rec.total_amount) if rec.total_amount is not None else None,
        "remark": rec.remark,
        "remarks": remarks,
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_41_BID_DOC_E_TENDER",
        "items": [
            {
                "id": it.id,
                "sr_no": it.sr_no,
                "description": it.description,
                "unit": it.unit,
                "quantity": float(it.quantity) if it.quantity is not None else None,
                "rate": float(it.rate) if it.rate is not None else None,
                "total_amount": float(it.total_amount) if it.total_amount is not None else None,
            }
            for it in (rec.items or [])
        ],
        "attachments": atts,
        "attachments_count": len(atts),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_bid_doc_e_tender():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentETenderCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None) or []
    data.pop("remarks", None)
    data.pop("attachments_count", None)
    form_code_val = data.pop("form_code", None) or "FORM_41_BID_DOC_E_TENDER"
    status_val = data.pop("status", None) or "completed"

    rec = BidDocumentETender(
        **{k: v for k, v in data.items() if hasattr(BidDocumentETender, k)},
        form_code=form_code_val,
        status=status_val,
    )
    for it in items_data:
        rec.items.append(BidDocumentETenderItem(
            sr_no=it.get("sr_no"),
            description=it.get("description", ""),
            unit=it.get("unit"),
            quantity=it.get("quantity"),
            rate=it.get("rate"),
            total_amount=it.get("total_amount"),
        ))

    db.session.add(rec)
    db.session.flush()
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "bid_document_e_tender", "FORM_41_BID_DOC_E_TENDER", 41, user_id)
    db.session.commit()

    serialized = _serialize_bid_doc_e_tender(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_41_BID_DOC_E_TENDER", rec.status, serialized)
    return jsonify(serialized), 201


def handle_get_bid_doc_e_tender(rec_id=None):
    if rec_id is not None:
        rec = db.session.get(BidDocumentETender, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"BidDocumentETender {rec_id} not found.", 404)
        return jsonify(_serialize_bid_doc_e_tender(rec)), 200
    project_id = request.args.get("project_id", type=int)
    q = BidDocumentETender.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    records = q.order_by(BidDocumentETender.id.desc()).all()
    return jsonify([_serialize_bid_doc_e_tender(r) for r in records]), 200


def handle_get_latest_bid_doc_e_tender():
    project_id = request.args.get("project_id", type=int)
    q = BidDocumentETender.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    rec = q.order_by(BidDocumentETender.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Bid Document E-Tender not found.", 404)
    return jsonify(_serialize_bid_doc_e_tender(rec)), 200


def handle_update_bid_doc_e_tender(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(BidDocumentETender, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentETender {rec_id} not found.", 404)
    try:
        raw_payload, files = _extract_payload_and_files()
        data = BidDocumentETenderUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    items_data = data.pop("items", None) if "items" in data else None
    data.pop("attachments_count", None)
    for k, v in data.items():
        if k not in ("remarks", "remark") and hasattr(rec, k):
            setattr(rec, k, v)
    if items_data is not None:
        rec.items.clear()
        for it in items_data:
            rec.items.append(BidDocumentETenderItem(
                sr_no=it.get("sr_no"),
                description=it.get("description", ""),
                unit=it.get("unit"),
                quantity=it.get("quantity"),
                rate=it.get("rate"),
                total_amount=it.get("total_amount"),
            ))
    _apply_remarks_and_attachments(rec, files, raw_payload, data, "bid_document_e_tender", "FORM_41_BID_DOC_E_TENDER", 41, user_id)
    db.session.commit()
    serialized = _serialize_bid_doc_e_tender(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_41_BID_DOC_E_TENDER", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_bid_doc_e_tender(rec_id: int):
    rec = db.session.get(BidDocumentETender, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"BidDocumentETender {rec_id} not found.", 404)
    project_id = rec.project_id
    for a in list_attachments(entity_type="bid_document_e_tender", entity_id=rec_id):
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
    return jsonify({"success": True, "message": "Bid Document E-Tender deleted successfully."}), 200


bid_document_e_tender_bp.route("/latest", methods=["GET"])(bid_document_e_tender_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_latest_bid_doc_e_tender)))
bid_document_e_tender_bp.route("", methods=["GET"])(bid_document_e_tender_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_e_tender)))
bid_document_e_tender_bp.route("/<int:rec_id>", methods=["GET"])(bid_document_e_tender_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_bid_doc_e_tender)))
bid_document_e_tender_bp.route("", methods=["POST"])(bid_document_e_tender_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_bid_doc_e_tender)))
bid_document_e_tender_bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(bid_document_e_tender_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_bid_doc_e_tender)))
bid_document_e_tender_bp.route("/<int:rec_id>", methods=["DELETE"])(bid_document_e_tender_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_bid_doc_e_tender)))


# =========================================================================
# 12. CLARIFICATION / SHORTFALL DOCUMENTS REQUEST RECEIVED (FORM_42)
# =========================================================================
def _serialize_clarification_request_received(rec: ClarificationRequestReceived) -> dict:
    atts = _serialize_attachments("clarification_request_received", rec.id)
    remarks = get_step_remarks_for_response(
        rec.project_id,
        _get_step_num_for_form(rec.project_id, ["FORM_42_CLARIFICATION_REQUEST_RECEIVED"], default=42),
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "customer_name": rec.customer_name,
        "clarification_received_date": rec.clarification_received_date.isoformat() if rec.clarification_received_date else None,
        "clarification_reference_no": rec.clarification_reference_no,
        "clarification_shortfall_details": rec.clarification_shortfall_details,
        "documents_requested_by_customer": rec.documents_requested_by_customer,
        "response_due_date": rec.response_due_date.isoformat() if rec.response_due_date else None,
        "items": rec.items if rec.items is not None else [],
        "remark": rec.remark,
        "remarks": remarks,
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_42_CLARIFICATION_REQUEST_RECEIVED",
        "attachments": atts,
        "attachments_count": len(atts),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_clarification_request_received():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = ClarificationRequestReceivedCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None)
    data.pop("remarks", None)
    data.pop("attachments_count", None)
    form_code_val = data.pop("form_code", None) or "FORM_42_CLARIFICATION_REQUEST_RECEIVED"
    status_val = data.pop("status", None) or "completed"

    rec = ClarificationRequestReceived(
        **{k: v for k, v in data.items() if hasattr(ClarificationRequestReceived, k)},
        items=items_data if items_data is not None else [],
        form_code=form_code_val,
        status=status_val,
    )

    db.session.add(rec)
    db.session.flush()
    _apply_remarks_and_attachments(
        rec, files, raw_payload, data,
        "clarification_request_received", "FORM_42_CLARIFICATION_REQUEST_RECEIVED", 42, user_id,
    )
    db.session.commit()

    serialized = _serialize_clarification_request_received(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_42_CLARIFICATION_REQUEST_RECEIVED", rec.status, serialized)
    return jsonify(serialized), 201


def handle_get_clarification_request_received(rec_id=None):
    if rec_id is not None:
        rec = db.session.get(ClarificationRequestReceived, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"ClarificationRequestReceived {rec_id} not found.", 404)
        return jsonify(_serialize_clarification_request_received(rec)), 200
    project_id = request.args.get("project_id", type=int)
    q = ClarificationRequestReceived.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    records = q.order_by(ClarificationRequestReceived.id.desc()).all()
    return jsonify([_serialize_clarification_request_received(r) for r in records]), 200


def handle_get_latest_clarification_request_received():
    project_id = request.args.get("project_id", type=int)
    q = ClarificationRequestReceived.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    rec = q.order_by(ClarificationRequestReceived.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Clarification request received not found.", 404)
    return jsonify(_serialize_clarification_request_received(rec)), 200


def handle_update_clarification_request_received(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(ClarificationRequestReceived, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ClarificationRequestReceived {rec_id} not found.", 404)
    try:
        raw_payload, files = _extract_payload_and_files()
        data = ClarificationRequestReceivedUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    data.pop("attachments_count", None)
    for k, v in data.items():
        if k not in ("remarks", "remark") and hasattr(rec, k):
            setattr(rec, k, v)
    _apply_remarks_and_attachments(
        rec, files, raw_payload, data,
        "clarification_request_received", "FORM_42_CLARIFICATION_REQUEST_RECEIVED", 42, user_id,
    )
    db.session.commit()
    serialized = _serialize_clarification_request_received(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_42_CLARIFICATION_REQUEST_RECEIVED", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_clarification_request_received(rec_id: int):
    rec = db.session.get(ClarificationRequestReceived, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ClarificationRequestReceived {rec_id} not found.", 404)
    project_id = rec.project_id
    for a in list_attachments(entity_type="clarification_request_received", entity_id=rec_id):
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
    return jsonify({"success": True, "message": "Clarification request received deleted successfully."}), 200


clarification_requests_received_bp.route("/latest", methods=["GET"])(clarification_requests_received_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_latest_clarification_request_received)))
clarification_requests_received_bp.route("", methods=["GET"])(clarification_requests_received_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_clarification_request_received)))
clarification_requests_received_bp.route("/<int:rec_id>", methods=["GET"])(clarification_requests_received_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_clarification_request_received)))
clarification_requests_received_bp.route("", methods=["POST"])(clarification_requests_received_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_clarification_request_received)))
clarification_requests_received_bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(clarification_requests_received_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_clarification_request_received)))
clarification_requests_received_bp.route("/<int:rec_id>", methods=["DELETE"])(clarification_requests_received_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_clarification_request_received)))


# =========================================================================
# 13. CLARIFICATION / SHORTFALL DOCUMENTS SUBMITTED (FORM_43)
# =========================================================================
def _serialize_clarification_document_submitted(rec: ClarificationDocumentSubmitted) -> dict:
    atts = _serialize_attachments("clarification_document_submitted", rec.id)
    remarks = get_step_remarks_for_response(
        rec.project_id,
        _get_step_num_for_form(rec.project_id, ["FORM_43_CLARIFICATION_SUBMITTED"], default=43),
        fallback_raw=rec.remark,
        entity_id=rec.id,
    )
    return {
        "id": rec.id,
        "project_id": rec.project_id,
        "customer_name": rec.customer_name,
        "clarification_received_date": rec.clarification_received_date.isoformat() if rec.clarification_received_date else None,
        "response_submission_date": rec.response_submission_date.isoformat() if rec.response_submission_date else None,
        "clarification_points": rec.clarification_points,
        "supporting_documents_submitted": rec.supporting_documents_submitted,
        "items": rec.items if rec.items is not None else [],
        "remark": rec.remark,
        "remarks": remarks,
        "status": rec.status or "completed",
        "form_code": rec.form_code or "FORM_43_CLARIFICATION_SUBMITTED",
        "attachments": atts,
        "attachments_count": len(atts),
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
        "updated_at": rec.updated_at.isoformat() if rec.updated_at else None,
    }


def handle_create_clarification_document_submitted():
    user_id = _get_user_id()
    try:
        raw_payload, files = _extract_payload_and_files()
        data = ClarificationDocumentSubmittedCreateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    project = db.session.get(Project, data["project_id"])
    if not project:
        return _error("PROJECT_NOT_FOUND", f"Project {data['project_id']} not found.", 404)

    items_data = data.pop("items", None)
    data.pop("remarks", None)
    data.pop("attachments_count", None)
    form_code_val = data.pop("form_code", None) or "FORM_43_CLARIFICATION_SUBMITTED"
    status_val = data.pop("status", None) or "completed"

    rec = ClarificationDocumentSubmitted(
        **{k: v for k, v in data.items() if hasattr(ClarificationDocumentSubmitted, k)},
        items=items_data if items_data is not None else [],
        form_code=form_code_val,
        status=status_val,
    )

    db.session.add(rec)
    db.session.flush()
    _apply_remarks_and_attachments(
        rec, files, raw_payload, data,
        "clarification_document_submitted", "FORM_43_CLARIFICATION_SUBMITTED", 43, user_id,
    )
    db.session.commit()

    serialized = _serialize_clarification_document_submitted(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_43_CLARIFICATION_SUBMITTED", rec.status, serialized)
    return jsonify(serialized), 201


def handle_get_clarification_document_submitted(rec_id=None):
    if rec_id is not None:
        rec = db.session.get(ClarificationDocumentSubmitted, rec_id)
        if not rec:
            return _error("NOT_FOUND", f"ClarificationDocumentSubmitted {rec_id} not found.", 404)
        return jsonify(_serialize_clarification_document_submitted(rec)), 200
    project_id = request.args.get("project_id", type=int)
    q = ClarificationDocumentSubmitted.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    records = q.order_by(ClarificationDocumentSubmitted.id.desc()).all()
    return jsonify([_serialize_clarification_document_submitted(r) for r in records]), 200


def handle_get_latest_clarification_document_submitted():
    project_id = request.args.get("project_id", type=int)
    q = ClarificationDocumentSubmitted.query
    if project_id:
        q = q.filter_by(project_id=project_id)
    rec = q.order_by(ClarificationDocumentSubmitted.id.desc()).first()
    if not rec:
        return _error("NOT_FOUND", "Clarification document submitted not found.", 404)
    return jsonify(_serialize_clarification_document_submitted(rec)), 200


def handle_update_clarification_document_submitted(rec_id: int):
    user_id = _get_user_id()
    rec = db.session.get(ClarificationDocumentSubmitted, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ClarificationDocumentSubmitted {rec_id} not found.", 404)
    try:
        raw_payload, files = _extract_payload_and_files()
        data = ClarificationDocumentSubmittedUpdateSchema().load(raw_payload)
    except ValidationError as err:
        return _error("VALIDATION_ERROR", err.messages, 422)

    data.pop("attachments_count", None)
    for k, v in data.items():
        if k not in ("remarks", "remark") and hasattr(rec, k):
            setattr(rec, k, v)
    _apply_remarks_and_attachments(
        rec, files, raw_payload, data,
        "clarification_document_submitted", "FORM_43_CLARIFICATION_SUBMITTED", 43, user_id,
    )
    db.session.commit()
    serialized = _serialize_clarification_document_submitted(rec)
    _sync_step(rec.project_id, rec.form_code or "FORM_43_CLARIFICATION_SUBMITTED", rec.status, serialized)
    return jsonify(serialized), 200


def handle_delete_clarification_document_submitted(rec_id: int):
    rec = db.session.get(ClarificationDocumentSubmitted, rec_id)
    if not rec:
        return _error("NOT_FOUND", f"ClarificationDocumentSubmitted {rec_id} not found.", 404)
    project_id = rec.project_id
    for a in list_attachments(entity_type="clarification_document_submitted", entity_id=rec_id):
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
    return jsonify({"success": True, "message": "Clarification document submitted deleted successfully."}), 200


clarification_documents_submitted_bp.route("/latest", methods=["GET"])(clarification_documents_submitted_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_latest_clarification_document_submitted)))
clarification_documents_submitted_bp.route("", methods=["GET"])(clarification_documents_submitted_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_clarification_document_submitted)))
clarification_documents_submitted_bp.route("/<int:rec_id>", methods=["GET"])(clarification_documents_submitted_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_get_clarification_document_submitted)))
clarification_documents_submitted_bp.route("", methods=["POST"])(clarification_documents_submitted_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_create_clarification_document_submitted)))
clarification_documents_submitted_bp.route("/<int:rec_id>", methods=["PATCH", "PUT"])(clarification_documents_submitted_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_update_clarification_document_submitted)))
clarification_documents_submitted_bp.route("/<int:rec_id>", methods=["DELETE"])(clarification_documents_submitted_bp.doc(security=[{"BearerAuth": []}])(jwt_required()(handle_delete_clarification_document_submitted)))

