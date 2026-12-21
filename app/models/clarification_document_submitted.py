from datetime import datetime

from app.extensions.database import db


class ClarificationDocumentSubmitted(db.Model):
    __tablename__ = "clarification_documents_submitted"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    customer_name = db.Column(db.String(255), nullable=True)
    clarification_received_date = db.Column(db.Date, nullable=True)
    response_submission_date = db.Column(db.Date, nullable=True)
    clarification_points = db.Column(db.Text, nullable=True)
    supporting_documents_submitted = db.Column(db.Text, nullable=True)
    items = db.Column(db.JSON, nullable=True)
    remark = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), default="completed", nullable=True)
    form_code = db.Column(
        db.String(100),
        default="FORM_43_CLARIFICATION_SUBMITTED",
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
        back_populates="clarification_documents_submitted",
    )

    def __repr__(self) -> str:
        return f"<ClarificationDocumentSubmitted {self.id}>"
