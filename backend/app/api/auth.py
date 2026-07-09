from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm  # noqa: F401 (kept for OpenAPI docs parity)
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.schemas import LoginIn, TokenOut, UserOut
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.models.entities import User
from app.services.audit import log_event

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower()).one_or_none()
    ok = user is not None and user.is_active and verify_password(body.password, user.password_hash)
    log_event(db, user.id if user else None, "auth.login", "user", user.id if user else None,
              {"success": ok})
    db.commit()
    if not ok:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    return TokenOut(access_token=create_access_token(user.id, user.role))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
