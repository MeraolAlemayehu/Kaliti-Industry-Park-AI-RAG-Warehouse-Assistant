"""Dashboard statistics computed from the database. Scoped to the caller's organization."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.entities import Conversation, Document, Organization, User
from app.services.access import readable_documents_query

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats")
def stats(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs_sub = readable_documents_query(user).subquery()
    doc_count = lambda status=None: select(func.count()).select_from(docs_sub).where(  # noqa: E731
        True if status is None else docs_sub.c.status == status)
    is_platform = user.role == "admin" and user.organization_id is None

    user_q = select(func.count(User.id))
    org_q = select(func.count(Organization.id))
    if not is_platform:
        user_q = user_q.where(User.organization_id == user.organization_id)
        org_q = org_q.where(Organization.id == user.organization_id)

    recent_docs = db.execute(
        select(Document.id, Document.title, Document.status, Document.created_at)
        .select_from(docs_sub.join(Document, Document.id == docs_sub.c.id))
        .order_by(Document.created_at.desc()).limit(5)
    ).all()
    recent_convs = db.execute(
        select(Conversation.id, Conversation.title, Conversation.updated_at)
        .where(Conversation.user_id == user.id).order_by(Conversation.updated_at.desc()).limit(5)
    ).all()

    return {
        "total_users": db.execute(user_q).scalar_one(),
        "total_organizations": db.execute(org_q).scalar_one(),
        "total_documents": db.execute(doc_count()).scalar_one(),
        "processed_documents": db.execute(doc_count("ready")).scalar_one(),
        "pending_documents": db.execute(doc_count("pending")).scalar_one()
            + db.execute(doc_count("processing")).scalar_one(),
        "failed_documents": db.execute(doc_count("failed")).scalar_one(),
        "recent_documents": [
            {"id": r.id, "title": r.title, "status": r.status, "created_at": r.created_at} for r in recent_docs
        ],
        "recent_conversations": [
            {"id": r.id, "title": r.title, "updated_at": r.updated_at} for r in recent_convs
        ],
    }
