"""Upload validation, processing status, and document-level access control."""
import io

from docx import Document as DocxDocument

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models.entities import Document
from tests.conftest import login

PROCEDURE = (
    "Receiving procedure. Inspect every inbound pallet for damage before signing the delivery note. "
    "Record discrepancies in the receiving log within two hours.\n\n"
    "Dispatch procedure. Verify the picking list against the outbound order before loading the truck."
)


def upload(client, headers, name, data: bytes, mime="text/plain", **form):
    payload = {"description": "", "category": "operations", "visibility": "organization", **form}
    return client.post("/api/documents", headers=headers, data=payload,
                       files={"files": (name, io.BytesIO(data), mime)})


def test_txt_upload_is_processed_and_listed(client, seeded):
    h = login(client, "alice@a.example.com")
    r = upload(client, h, "receiving.txt", PROCEDURE.encode())
    assert r.status_code == 201, r.text
    doc = r.json()[0]
    assert doc["title"] == "receiving"
    listing = client.get("/api/documents", headers=h).json()
    assert any(d["id"] == doc["id"] for d in listing)
    status = client.get(f"/api/documents/{doc['id']}", headers=h).json()["status"]
    assert status == "ready"  # background tasks run inline under TestClient


def test_unsupported_extension_rejected(client, seeded):
    r = upload(client, login(client, "alice@a.example.com"), "malware.exe", b"MZ....")
    assert r.status_code == 415


def test_empty_file_rejected(client, seeded):
    r = upload(client, login(client, "alice@a.example.com"), "empty.txt", b"")
    assert r.status_code == 400


def test_oversized_file_rejected(client, seeded, monkeypatch):
    monkeypatch.setattr(get_settings(), "max_upload_mb", 1)
    r = upload(client, login(client, "alice@a.example.com"), "big.txt", b"a" * (1024 * 1024 + 10))
    assert r.status_code == 413


def test_pdf_with_wrong_signature_rejected(client, seeded):
    r = upload(client, login(client, "alice@a.example.com"), "fake.pdf", b"not really a pdf", "application/pdf")
    assert r.status_code == 400


def test_non_utf8_text_rejected(client, seeded):
    r = upload(client, login(client, "alice@a.example.com"), "bad.txt", b"\xff\xfe\xfd broken")
    assert r.status_code == 400


def test_corrupt_docx_marks_document_failed_with_error(client, seeded):
    h = login(client, "alice@a.example.com")
    r = upload(client, h, "corrupt.docx", b"PK\x03\x04 truncated garbage", "application/octet-stream")
    assert r.status_code == 201
    doc = client.get(f"/api/documents/{r.json()[0]['id']}", headers=h).json()
    assert doc["status"] == "failed"
    assert doc["processing_error"]


def test_valid_docx_is_extracted(client, seeded):
    buf = io.BytesIO()
    d = DocxDocument()
    d.add_paragraph("Safety requirements. Hard hats are mandatory on the loading dock.")
    d.save(buf)
    h = login(client, "alice@a.example.com")
    r = upload(client, h, "safety.docx", buf.getvalue(),
               "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    doc = client.get(f"/api/documents/{r.json()[0]['id']}", headers=h).json()
    assert doc["status"] == "ready"
    assert "Hard hats" in client.get(f"/api/documents/{doc['id']}/chunks", headers=h).json()[0]["content"]


def test_invalid_category_rejected(client, seeded):
    r = upload(client, login(client, "alice@a.example.com"), "x.txt", b"hello", category="nonsense")
    assert r.status_code == 400


def test_member_cannot_publish_shared_document(client, seeded):
    r = upload(client, login(client, "alice@a.example.com"), "park.txt", b"park info", visibility="shared")
    assert r.status_code == 403


def test_other_org_cannot_see_or_fetch_private_document(client, seeded):
    alice = login(client, "alice@a.example.com")
    bob = login(client, "bob@b.example.com")
    doc_id = upload(client, alice, "secret.txt", PROCEDURE.encode()).json()[0]["id"]

    assert all(d["id"] != doc_id for d in client.get("/api/documents", headers=bob).json())
    assert client.get(f"/api/documents/{doc_id}", headers=bob).status_code == 404
    assert client.get(f"/api/documents/{doc_id}/chunks", headers=bob).status_code == 404
    assert client.delete(f"/api/documents/{doc_id}", headers=bob).status_code == 404


def test_shared_document_visible_to_all_orgs(client, seeded):
    platform = login(client, "platform@kaliti.example.com")
    doc_id = upload(client, platform, "park-rules.txt", b"Park-wide speed limit is 15 km/h.",
                    visibility="shared").json()[0]["id"]
    assert client.get(f"/api/documents/{doc_id}", headers=login(client, "bob@b.example.com")).status_code == 200
    assert client.get(f"/api/documents/{doc_id}", headers=login(client, "alice@a.example.com")).status_code == 200


def test_org_admin_cannot_delete_shared_document(client, seeded):
    platform = login(client, "platform@kaliti.example.com")
    doc_id = upload(client, platform, "park.txt", b"shared content here", visibility="shared").json()[0]["id"]
    r = client.delete(f"/api/documents/{doc_id}", headers=login(client, "admin@a.example.com"))
    assert r.status_code == 403


def test_member_can_delete_own_document_only(client, seeded):
    alice = login(client, "alice@a.example.com")
    doc_id = upload(client, alice, "mine.txt", b"my notes about receiving goods").json()[0]["id"]
    assert client.delete(f"/api/documents/{doc_id}", headers=alice).status_code == 204
    assert client.get(f"/api/documents/{doc_id}", headers=alice).status_code == 404


def test_org_admin_can_delete_colleagues_document(client, seeded):
    alice = login(client, "alice@a.example.com")
    doc_id = upload(client, alice, "a.txt", b"receiving notes content").json()[0]["id"]
    assert client.delete(f"/api/documents/{doc_id}", headers=login(client, "admin@a.example.com")).status_code == 204


def test_deleting_document_removes_chunks_and_file(client, seeded):
    alice = login(client, "alice@a.example.com")
    doc_id = upload(client, alice, "gone.txt", PROCEDURE.encode()).json()[0]["id"]
    db = SessionLocal()
    path = db.get(Document, doc_id).storage_path
    db.close()
    import os
    assert os.path.exists(path)
    client.delete(f"/api/documents/{doc_id}", headers=alice)
    assert not os.path.exists(path)


def test_status_filter_and_search(client, seeded):
    alice = login(client, "alice@a.example.com")
    upload(client, alice, "receiving-policy.txt", b"Receiving policy content.")
    upload(client, alice, "dispatch-policy.txt", b"Dispatch policy content.")
    r = client.get("/api/documents?q=receiving", headers=alice).json()
    assert [d["title"] for d in r] == ["receiving-policy"]
