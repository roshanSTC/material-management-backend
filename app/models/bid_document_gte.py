from datetime import datetime

from app.extensions.database import db


class BidDocumentGte(db.Model):
    __tablename__ = "bid_document_gtes"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    customer_name = db.Column(db.String(255), nullable=True)
    tender_title = db.Column(db.Text, nullable=True)
    tender_no = db.Column(db.String(100), nullable=True)
    tender_issue_date = db.Column(db.Date, nullable=True)
    closing_date_time = db.Column(db.DateTime, nullable=True)
    opening_date_time = db.Column(db.DateTime, nullable=True)
    total_no_corrigendum_issued = db.Column(db.Integer, default=0, nullable=True)
    bid_submission_date = db.Column(db.Date, nullable=True)
    delivery_terms = db.Column(db.String(100), nullable=True)
    delivery_period = db.Column(db.String(100), nullable=True)
    bid_validity = db.Column(db.String(100), nullable=True)
    payment_terms = db.Column(db.String(255), nullable=True)
    warranty_period = db.Column(db.String(100), nullable=True)
    gst_pct = db.Column(db.Numeric(10, 2), nullable=True)
    currency = db.Column(db.String(20), nullable=True)
    total_net_amount = db.Column(db.Numeric(15, 2), nullable=True)
    total_gross_amount = db.Column(db.Numeric(15, 2), nullable=True)
    gst_amount = db.Column(db.Numeric(15, 2), nullable=True)
    total_amount = db.Column(db.Numeric(15, 2), nullable=True)
    remark = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), default="completed", nullable=True)
    form_code = db.Column(db.String(100), default="FORM_38_BID_DOC_GTE", nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    project = db.relationship(
        "Project",
        back_populates="bid_document_gtes",
    )
    items = db.relationship(
        "BidDocumentGteItem",
        back_populates="bid_document_gte",
        cascade="all, delete-orphan",
        lazy="select",
        order_by="BidDocumentGteItem.sr_no.asc()",
    )

    def __repr__(self) -> str:
        return f"<BidDocumentGte {self.id}: {self.tender_no}>"


class BidDocumentGteItem(db.Model):
    __tablename__ = "bid_document_gte_items"

    id = db.Column(db.Integer, primary_key=True)
    bid_document_gte_id = db.Column(
        db.Integer,
        db.ForeignKey("bid_document_gtes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sr_no = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=True)
    hsn_sac = db.Column(db.String(50), nullable=True)
    quantity = db.Column(db.Numeric(15, 3), nullable=True)
    unit_price = db.Column(db.Numeric(15, 2), nullable=True)
    total_amount = db.Column(db.Numeric(15, 2), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    bid_document_gte = db.relationship(
        "BidDocumentGte",
        back_populates="items",
    )

    def __repr__(self) -> str:
        return f"<BidDocumentGteItem {self.id}: {self.description}>"
