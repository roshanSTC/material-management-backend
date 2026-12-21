from datetime import datetime

from app.extensions.database import db


class ClarificationRequestReceived(db.Model):
    __tablename__ = "clarification_requests_received"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    customer_name = db.Column(db.String(255), nullable=True)
    clarification_received_date = db.Column(db.Date, nullable=True)
    clarification_reference_no = db.Column(db.String(100), nullable=True)
    clarification_shortfall_details = db.Column(db.Text, nullable=True)
    documents_requested_by_customer = db.Column(db.Text, nullable=True)
    response_due_date = db.Column(db.Date, nullable=True)
    items = db.Column(db.JSON, nullable=True)
    remark = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), default="completed", nullable=True)
    form_code = db.Column(
        db.String(100),
        default="FORM_42_CLARIFICATION_REQUEST_RECEIVED",
        nullable=True,
    )
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    project = db.relationship(
        "Project",
        back_populates="clarification_requests_received",
    )

    def __repr__(self) -> str:
        return f"<ClarificationRequestReceived {self.id}: {self.clarification_reference_no}>"
