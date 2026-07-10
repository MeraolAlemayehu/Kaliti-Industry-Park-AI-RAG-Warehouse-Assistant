from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm  # noqa: F401 (kept for OpenAPI docs parity)
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.schemas import LoginIn, TokenOut, UserOut
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.models.entities import User
from app.services.audit import log_event
