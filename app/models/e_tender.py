from datetime import datetime

from app.extensions.database import db


class ETender(db.Model):
    __tablename__ = "e_tenders"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tender_title = db.Column(db.Text, nullable=True)
    tender_no = db.Column(db.String(100), nullable=True)
    tender_issue_date = db.Column(db.Date, nullable=True)
    closing_date_time = db.Column(db.DateTime, nullable=True)
    opening_date_time = db.Column(db.DateTime, nullable=True)
    tender_fee = db.Column(db.Numeric(15, 2), nullable=True)
    emd = db.Column(db.Numeric(15, 2), nullable=True)
    currency = db.Column(db.String(20), nullable=True)
    supply_location = db.Column(db.String(255), nullable=True)
    remark = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), default="completed", nullable=True)
    form_code = db.Column(db.String(100), default="FORM_40_E_TENDER", nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    project = db.relationship(
        "Project",
        back_populates="e_tenders",
    )
    items = db.relationship(
        "ETenderItem",
        back_populates="e_tender",
        cascade="all, delete-orphan",
        lazy="select",
        order_by="ETenderItem.sr_no.asc()",
    )

    def __repr__(self) -> str:
        return f"<ETender {self.id}: {self.tender_no}>"


class ETenderItem(db.Model):
    __tablename__ = "e_tender_items"

    id = db.Column(db.Integer, primary_key=True)
    e_tender_id = db.Column(
        db.Integer,
        db.ForeignKey("e_tenders.id", ondelete="CASCADE"),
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

    e_tender = db.relationship(
        "ETender",
        back_populates="items",
    )

    def __repr__(self) -> str:
        return f"<ETenderItem {self.id}: {self.description}>"
