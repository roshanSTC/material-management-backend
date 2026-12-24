from datetime import datetime

from app.extensions.database import db


class BidDocumentEoi(db.Model):
    __tablename__ = "bid_document_eois"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    eoi_title = db.Column(db.Text, nullable=True)
    eoi_no = db.Column(db.String(100), nullable=True)
    eoi_date = db.Column(db.Date, nullable=True)
    eoi_closing_date_time = db.Column(db.DateTime, nullable=True)
    eoi_opening_date_time = db.Column(db.DateTime, nullable=True)
    total_no_corrigendum_issued = db.Column(db.Integer, default=0, nullable=True)
    bid_submission_date = db.Column(db.Date, nullable=True)
    currency = db.Column(db.String(20), nullable=True)
    total_net_amount = db.Column(db.Numeric(15, 2), nullable=True)
    total_gross_amount = db.Column(db.Numeric(15, 2), nullable=True)
    total_amount = db.Column(db.Numeric(15, 2), nullable=True)
    remark = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), default="completed", nullable=True)
    form_code = db.Column(db.String(100), default="FORM_39_BID_DOC_EOI", nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    project = db.relationship(
        "Project",
        back_populates="bid_document_eois",
    )
    items = db.relationship(
        "BidDocumentEoiItem",
        back_populates="bid_document_eoi",
        cascade="all, delete-orphan",
        lazy="select",
        order_by="BidDocumentEoiItem.sr_no.asc()",
    )

    def __repr__(self) -> str:
        return f"<BidDocumentEoi {self.id}: {self.eoi_no}>"


class BidDocumentEoiItem(db.Model):
    __tablename__ = "bid_document_eoi_items"

    id = db.Column(db.Integer, primary_key=True)
    bid_document_eoi_id = db.Column(
        db.Integer,
        db.ForeignKey("bid_document_eois.id", ondelete="CASCADE"),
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

    bid_document_eoi = db.relationship(
        "BidDocumentEoi",
        back_populates="items",
    )

    def __repr__(self) -> str:
        return f"<BidDocumentEoiItem {self.id}: {self.description}>"
