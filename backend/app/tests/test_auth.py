from tests.conftest import PASSWORD, login


def test_login_success_returns_token(client, seeded):
    r = client.post("/api/auth/login", json={"email": "alice@a.example.com", "password": PASSWORD})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"


def test_login_wrong_password_rejected(client, seeded):
    r = client.post("/api/auth/login", json={"email": "alice@a.example.com", "password": "wrong-password!!"})
    assert r.status_code == 401


def test_login_unknown_email_gives_same_error(client, seeded):
    r = client.post("/api/auth/login", json={"email": "nobody@x.example.com", "password": PASSWORD})
    assert r.status_code == 401
    assert r.json()["detail"] == "Invalid email or password"


def test_me_requires_token(client, seeded):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_me_returns_current_user(client, seeded):
    r = client.get("/api/auth/me", headers=login(client, "alice@a.example.com"))
    assert r.status_code == 200
    assert r.json()["email"] == "alice@a.example.com"
    assert "password_hash" not in r.json()


def test_deactivated_user_loses_access(client, seeded):
    headers = login(client, "alice@a.example.com")
    from app.core.database import SessionLocal
    from app.models.entities import User
    db = SessionLocal()
    db.query(User).filter(User.email == "alice@a.example.com").update({"is_active": False})
    db.commit()
    db.close()
    assert client.get("/api/auth/me", headers=headers).status_code == 401
    assert client.post("/api/auth/login", json={"email": "alice@a.example.com", "password": PASSWORD}).status_code == 401


def test_passwords_are_hashed_not_stored_plain():
    from app.core.security import hash_password, verify_password
    h = hash_password("a-long-password")
    assert "a-long-password" not in h
    assert verify_password("a-long-password", h)
    assert not verify_password("another-password", h)
