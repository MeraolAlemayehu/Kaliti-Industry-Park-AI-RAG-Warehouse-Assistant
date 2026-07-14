"""Conversations and grounded question answering. Conversations are private to their owner."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.schemas import ChatIn, ChatOut, ConversationOut, ConversationRename
from app.core.database import get_db
from app.models.entities import Conversation, Message, User
from app.rag.engine import answer_question
from app.services.audit import log_event

router = APIRouter(prefix="/chat", tags=["chat"])


def _own_conversation(db: Session, user: User, conversation_id: int) -> Conversation:
    conv = db.get(Conversation, conversation_id)
    if conv is None or conv.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Conversation not found")
    return conv


@router.post("", response_model=ChatOut)
def ask(body: ChatIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if body.conversation_id is None:
        conv = Conversation(user_id=user.id, organization_id=user.organization_id,
                            title=body.question[:60])
        db.add(conv)
        db.flush()
    else:
        conv = _own_conversation(db, user, body.conversation_id)

    history = [{"role": m.role, "content": m.content} for m in conv.messages]
    try:
        result = answer_question(db, user, body.question, history)
    except Exception:
        db.rollback()
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE,
                            "The AI provider is unavailable. Please try again later.")

    db.add(Message(conversation_id=conv.id, role="user", content=body.question))
    db.add(Message(conversation_id=conv.id, role="assistant", content=result.answer,
                   citations=result.citations))
    log_event(db, user.id, "ai.query", "conversation", conv.id,
              {"sources": len(result.citations), "insufficient": result.insufficient})
    db.commit()
    return ChatOut(conversation_id=conv.id, answer=result.answer,
                   insufficient=result.insufficient, citations=result.citations)


@router.get("/conversations", response_model=list[ConversationOut])
def list_conversations(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = (select(Conversation).where(Conversation.user_id == user.id)
            .order_by(Conversation.updated_at.desc()).limit(limit).offset(offset))
    return db.execute(stmt).scalars().all()


@router.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = _own_conversation(db, user, conversation_id)
    return {
        "id": conv.id,
        "title": conv.title,
        "messages": [
            {"id": m.id, "role": m.role, "content": m.content, "citations": m.citations, "created_at": m.created_at}
            for m in conv.messages
        ],
    }


@router.patch("/conversations/{conversation_id}", response_model=ConversationOut)
def rename_conversation(conversation_id: int, body: ConversationRename,
                        user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = _own_conversation(db, user, conversation_id)
    conv.title = body.title
    db.commit()
    db.refresh(conv)
    return conv


@router.delete("/conversations/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = _own_conversation(db, user, conversation_id)
    db.delete(conv)
    db.commit()
    return None
