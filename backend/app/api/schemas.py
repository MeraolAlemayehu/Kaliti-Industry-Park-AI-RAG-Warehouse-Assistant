"""Request and response schemas."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: str
    organization_id: int | None
    is_active: bool
    created_at: datetime


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=200)
    password: str = Field(min_length=10, max_length=256)
    role: str = Field(default="member", pattern="^(admin|member)$")
    organization_id: int | None = None


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=200)
    role: str | None = Field(default=None, pattern="^(admin|member)$")
    organization_id: int | None = None
    is_active: bool | None = None


class OrgIn(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str = Field(default="", max_length=2000)


class OrgUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    is_active: bool | None = None


class OrgOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str
    is_active: bool
    created_at: datetime


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    category: str
    visibility: str
    file_type: str
    original_filename: str
    size_bytes: int
    status: str
    processing_error: str | None
    version: int
    organization_id: int | None
    owner_id: int
    created_at: datetime


class ChatIn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    conversation_id: int | None = None


class CitationOut(BaseModel):
    label: str
    document_id: int
    chunk_id: int
    title: str
    excerpt: str
    score: float


class ChatOut(BaseModel):
    conversation_id: int
    answer: str
    insufficient: bool
    citations: list[CitationOut]


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationRename(BaseModel):
    title: str = Field(min_length=1, max_length=200)
