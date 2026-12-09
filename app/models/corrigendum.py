from datetime import datetime

from app.extensions.database import db


class Corrigendum(db.Model):
    __tablename__ = "corrigendums"

    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    corrigendum_no = db.Column(
        db.String(100),
        nullable=False,
    )
    against_ref_no = db.Column(
        db.String(100),
        nullable=True,
    )
    ref_title = db.Column(
        db.Text,
        nullable=True,
    )
    issue_date = db.Column(
        db.Date,
        nullable=True,
    )
    closing_date_time = db.Column(
        db.DateTime,
        nullable=True,
    )
    opening_date_time = db.Column(
        db.DateTime,
        nullable=True,
    )
    payment_terms = db.Column(
        db.Text,
        nullable=True,
    )
    emd = db.Column(
        db.String(100),
        nullable=True,
    )
    delivery_schedule = db.Column(
        db.Text,
        nullable=True,
    )
    tender_fee = db.Column(
        db.String(100),
        nullable=True,
    )
    technical_specifications = db.Column(
        db.Text,
        nullable=True,
    )
    remark = db.Column(
        db.Text,
        nullable=True,
    )
    tender_snapshot = db.Column(
        db.JSON,
        nullable=True,
    )
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    project = db.relationship(
        "Project",
        back_populates="corrigendums",
    )
    items = db.relationship(
        "CorrigendumItem",
        back_populates="corrigendum",
        cascade="all, delete-orphan",
        order_by="CorrigendumItem.sr_no.asc(), CorrigendumItem.id.asc()",
    )

    def __repr__(self) -> str:
        return f"<Corrigendum {self.id}: {self.corrigendum_no}>"


class CorrigendumItem(db.Model):
    __tablename__ = "corrigendum_items"

    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    corrigendum_id = db.Column(
        db.Integer,
        db.ForeignKey("corrigendums.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sr_no = db.Column(
        db.Integer,
        nullable=True,
    )
    as_per_tender_doc = db.Column(
        db.Text,
        nullable=True,
    )
    as_per_corrigendum = db.Column(
        db.Text,
        nullable=True,
    )
    description = db.Column(
        db.Text,
        nullable=True,
    )
    unit = db.Column(
        db.String(50),
        nullable=True,
    )
    quantity = db.Column(
        db.Numeric(15, 3),
        nullable=True,
    )
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    corrigendum = db.relationship(
        "Corrigendum",
        back_populates="items",
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "corrigendum_id": self.corrigendum_id,
            "sr_no": self.sr_no,
            "as_per_tender_doc": self.as_per_tender_doc,
            "as_per_corrigendum": self.as_per_corrigendum,
            "description": self.description,
            "unit": self.unit,
            "quantity": float(self.quantity) if self.quantity is not None else None,
        }

    def __repr__(self) -> str:
        return f"<CorrigendumItem {self.id}: sr_no={self.sr_no}>"
