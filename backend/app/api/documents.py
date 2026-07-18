"""Document upload, listing, detail, and deletion with validation and background processing."""
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.schemas import DocumentOut
from app.core.config import get_settings
from app.core.database import get_db
from app.models.entities import Document, DocumentChunk, User
from app.services.access import can_modify_document, get_readable_document, readable_documents_query
from app.services.audit import log_event
from app.services.ingestion import process_document

router = APIRouter(prefix="/documents", tags=["documents"])

MAGIC = {"pdf": (b"%PDF",), "docx": (b"PK\x03\x04",)}
CATEGORIES = {"general", "operations", "safety", "inventory", "receiving", "dispatch", "policy", "other"}


def _validate(filename: str, data: bytes) -> str:
    s = get_settings()
    ext = Path(filename or "").suffix.lower().lstrip(".")
    if ext not in s.allowed_extension_set:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, f"File type '{ext or 'none'}' is not allowed")
    if len(data) == 0:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "File is empty")
    if len(data) > s.max_upload_mb * 1024 * 1024:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, f"File exceeds {s.max_upload_mb} MB")
    signatures = MAGIC.get(ext)
    if signatures and not any(data.startswith(sig) for sig in signatures):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"File content does not match .{ext}")
    if ext in ("txt", "csv"):
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"{ext.upper()} file must be UTF-8 encoded")
    return ext


def _to_out(doc: Document) -> DocumentOut:
    return DocumentOut.model_validate(doc)


@router.post("", response_model=list[DocumentOut], status_code=201)
async def upload_documents(
    background: BackgroundTasks,
    files: list[UploadFile] = File(...),
    description: str = Form(default="", max_length=2000),
    category: str = Form(default="general"),
    visibility: str = Form(default="organization", pattern="^(organization|shared)$"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if category not in CATEGORIES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Category must be one of {sorted(CATEGORIES)}")
    if visibility == "shared" and user.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only administrators may publish shared park documents")
    if visibility == "organization" and user.organization_id is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Users without an organization can only upload shared documents")
    if len(files) > 20:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Upload at most 20 files per request")

    s = get_settings()
    upload_root = Path(s.upload_dir)
    created: list[Document] = []
    for f in files:
        data = await f.read(s.max_upload_mb * 1024 * 1024 + 1)
        ext = _validate(f.filename or "", data)
        org_dir = upload_root / str(user.organization_id or "shared")
        org_dir.mkdir(parents=True, exist_ok=True)
        stored = org_dir / f"{uuid.uuid4().hex}.{ext}"
        stored.write_bytes(data)

        doc = Document(
            organization_id=None if visibility == "shared" else user.organization_id,
            owner_id=user.id,
            title=Path(f.filename).stem[:300],
            description=description,
            category=category,
            visibility=visibility,
            file_type=ext,
            original_filename=f.filename[:300],
            storage_path=str(stored),
            size_bytes=len(data),
            status="pending",
        )
        db.add(doc)
        db.flush()
        log_event(db, user.id, "document.upload", "document", doc.id,
                  {"file_type": ext, "size_bytes": len(data), "visibility": visibility})
        created.append(doc)
    db.commit()

    for doc in created:
        db.refresh(doc)
        background.add_task(process_document, doc.id)
    return [_to_out(d) for d in created]


@router.get("", response_model=list[DocumentOut])
def list_documents(
    q: str | None = Query(default=None, max_length=200),
    category: str | None = None,
    status_filter: str | None = Query(default=None, alias="status", pattern="^(pending|processing|ready|failed)$"),
    visibility: str | None = Query(default=None, pattern="^(organization|shared)$"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = readable_documents_query(user)
    if q:
        stmt = stmt.where(Document.title.ilike(f"%{q}%"))
    if category:
        stmt = stmt.where(Document.category == category)
    if status_filter:
        stmt = stmt.where(Document.status == status_filter)
    if visibility:
        stmt = stmt.where(Document.visibility == visibility)
    rows = db.execute(stmt.order_by(Document.created_at.desc()).limit(limit).offset(offset)).scalars().all()
    return [_to_out(d) for d in rows]


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = get_readable_document(db, user, document_id)
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    return _to_out(doc)


@router.get("/{document_id}/chunks")
def get_chunks(document_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = get_readable_document(db, user, document_id)
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    rows = db.execute(
        select(DocumentChunk.id, DocumentChunk.chunk_index, DocumentChunk.content)
        .where(DocumentChunk.document_id == doc.id).order_by(DocumentChunk.chunk_index)
    ).all()
    return [{"id": r.id, "chunk_index": r.chunk_index, "content": r.content} for r in rows]


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = get_readable_document(db, user, document_id)
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    if not can_modify_document(user, doc):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You may not delete this document")
    path = Path(doc.storage_path)
    log_event(db, user.id, "document.delete", "document", doc.id, {"title": doc.title})
    db.delete(doc)
    db.commit()
    path.unlink(missing_ok=True)
    return None
