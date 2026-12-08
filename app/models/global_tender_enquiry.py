from datetime import datetime

from app.extensions.database import db


class GlobalTenderEnquiry(db.Model):
    __tablename__ = "global_tender_enquiries"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    customer_name = db.Column(db.String(255), nullable=True)
    tender_title = db.Column(db.String(255), nullable=True)
    tender_no = db.Column(db.String(100), nullable=True)
    tender_issue_date = db.Column(db.Date, nullable=True)
    closing_date_time = db.Column(db.DateTime, nullable=True)
    opening_date_time = db.Column(db.DateTime, nullable=True)
    tender_fee = db.Column(db.Numeric(15, 2), nullable=True)
    emd = db.Column(db.Numeric(15, 2), nullable=True)
    mode_of_submission = db.Column(db.String(100), nullable=True)
    validity = db.Column(db.String(100), nullable=True)
    delivery_terms = db.Column(db.String(100), nullable=True)
    delivery_period = db.Column(db.String(100), nullable=True)
    payment_terms = db.Column(db.String(255), nullable=True)
    warranty_period = db.Column(db.String(100), nullable=True)
    currency = db.Column(db.String(20), nullable=True)
    remark = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), default="completed", nullable=True)
    form_code = db.Column(db.String(100), default="FORM_37_GTE", nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    project = db.relationship(
        "Project",
        back_populates="global_tender_enquiries",
    )
    items = db.relationship(
        "GlobalTenderEnquiryItem",
        back_populates="global_tender_enquiry",
        cascade="all, delete-orphan",
        lazy="select",
        order_by="GlobalTenderEnquiryItem.sr_no.asc()",
    )

    def __repr__(self) -> str:
        return f"<GlobalTenderEnquiry {self.id}: {self.tender_no}>"


class GlobalTenderEnquiryItem(db.Model):
    __tablename__ = "global_tender_enquiry_items"

    id = db.Column(db.Integer, primary_key=True)
    global_tender_enquiry_id = db.Column(
        db.Integer,
        db.ForeignKey("global_tender_enquiries.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sr_no = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=True)
    unit = db.Column(db.String(50), nullable=True)
    quantity = db.Column(db.Numeric(15, 3), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    global_tender_enquiry = db.relationship(
        "GlobalTenderEnquiry",
        back_populates="items",
    )

    def __repr__(self) -> str:
        return f"<GlobalTenderEnquiryItem {self.id}: {self.description}>"
