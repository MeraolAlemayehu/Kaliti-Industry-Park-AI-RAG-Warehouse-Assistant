"""Test configuration. Uses an isolated SQLite database, temp uploads, and the offline mock providers."""
import os
import tempfile

_TMP = tempfile.mkdtemp(prefix="kaliti-test-")
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP}/test.db"
os.environ["UPLOAD_DIR"] = f"{_TMP}/uploads"
os.environ["LLM_PROVIDER"] = "mock"
os.environ["EMBEDDING_PROVIDER"] = "mock"
os.environ["JWT_SECRET"] = "test-secret-do-not-use-in-production"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine, init_db  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.main import app  # noqa: E402
from app.models.entities import Organization, User  # noqa: E402

PASSWORD = "correct-horse-battery"


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(bind=engine)
    init_db()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def seeded():
    """Two organizations with a member each, plus a platform admin (no organization)."""
    db = SessionLocal()
    org_a = Organization(name="Org A")
    org_b = Organization(name="Org B")
    db.add_all([org_a, org_b])
    db.flush()
    admin = User(email="platform@kaliti.example.com", full_name="Platform Admin",
                 password_hash=hash_password(PASSWORD), role="admin", organization_id=None)
    alice = User(email="alice@a.example.com", full_name="Alice Member",
                 password_hash=hash_password(PASSWORD), role="member", organization_id=org_a.id)
    bob = User(email="bob@b.example.com", full_name="Bob Member",
               password_hash=hash_password(PASSWORD), role="member", organization_id=org_b.id)
    org_admin_a = User(email="admin@a.example.com", full_name="Org A Admin",
                       password_hash=hash_password(PASSWORD), role="admin", organization_id=org_a.id)
    db.add_all([admin, alice, bob, org_admin_a])
    db.commit()
    ids = {"org_a": org_a.id, "org_b": org_b.id}
    db.close()
    return ids


def login(client, email: str) -> dict:
    r = client.post("/api/auth/login", json={"email": email, "password": PASSWORD})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def settings():
    return get_settings()
