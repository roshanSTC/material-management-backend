import io
from types import SimpleNamespace

import pytest
from flask import Flask
from flask_jwt_extended import JWTManager, create_access_token

from app.routes.attachment import attachment_bp


@pytest.fixture
def attachment_client(monkeypatch):
    app = Flask(__name__)
    app.config["TESTING"] = True
    app.config["JWT_SECRET_KEY"] = "test-attachment-secret"
    JWTManager(app)
    app.register_blueprint(attachment_bp)

    sample_bytes = b"%PDF-1.4\n%sample"
    sample_attachment = SimpleNamespace(
        id=42,
        file_name="specs.pdf",
        storage_key="attachments/test/specs.pdf",
        content_type="application/pdf",
    )

    class FakeStorage:
        def get(self, key):
            assert key == sample_attachment.storage_key
            return io.BytesIO(sample_bytes)

    monkeypatch.setattr(
        "app.routes.attachment.get_attachment",
        lambda attachment_id: sample_attachment if attachment_id == 42 else (_ for _ in ()).throw(
            __import__("app.services.attachment_service", fromlist=["AttachmentNotFoundError"]).AttachmentNotFoundError("Attachment not found.")
        ),
    )
    monkeypatch.setattr("app.routes.attachment.get_storage", lambda: FakeStorage())

    with app.app_context():
        token = create_access_token(identity="1")

    return app.test_client(), {"Authorization": f"Bearer {token}"}


def test_download_attachment_sets_attachment_disposition(attachment_client):
    client, headers = attachment_client
    resp = client.get("/api/v1/attachments/42/download", headers=headers)
    assert resp.status_code == 200
    assert resp.headers["Content-Type"].startswith("application/pdf")
    assert "attachment" in resp.headers["Content-Disposition"]
    assert "specs.pdf" in resp.headers["Content-Disposition"]


def test_download_attachment_with_inline_flag_sets_inline_disposition(attachment_client):
    client, headers = attachment_client
    resp = client.get("/api/v1/attachments/42/download?inline=true", headers=headers)
    assert resp.status_code == 200
    assert "inline" in resp.headers["Content-Disposition"]
    assert "specs.pdf" in resp.headers["Content-Disposition"]


def test_preview_attachment_sets_inline_disposition(attachment_client):
    client, headers = attachment_client
    resp = client.get("/api/v1/attachments/42/preview", headers=headers)
    assert resp.status_code == 200
    assert resp.headers["Content-Type"].startswith("application/pdf")
    assert "inline" in resp.headers["Content-Disposition"]
    assert "specs.pdf" in resp.headers["Content-Disposition"]


def test_preview_attachment_returns_404_when_missing(attachment_client):
    client, headers = attachment_client
    resp = client.get("/api/v1/attachments/999/preview", headers=headers)
    assert resp.status_code == 404
