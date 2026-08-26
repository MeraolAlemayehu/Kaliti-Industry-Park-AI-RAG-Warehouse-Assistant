"""Authorization and organization-isolation tests."""
from tests.conftest import login


def test_member_cannot_create_organization(client, seeded):
    r = client.post("/api/admin/organizations", json={"name": "Sneaky"}, headers=login(client, "alice@a.example.com"))
    assert r.status_code == 403


def test_org_admin_cannot_create_organization(client, seeded):
    r = client.post("/api/admin/organizations", json={"name": "Nope"}, headers=login(client, "admin@a.example.com"))
    assert r.status_code == 403


def test_platform_admin_creates_organization(client, seeded):
    r = client.post("/api/admin/organizations", json={"name": "Warehouse Ops"}, headers=login(client, "platform@kaliti.example.com"))
    assert r.status_code == 201


def test_org_admin_lists_only_own_org(client, seeded):
    r = client.get("/api/admin/organizations", headers=login(client, "admin@a.example.com"))
    assert [o["name"] for o in r.json()] == ["Org A"]


def test_org_admin_cannot_create_user_in_other_org(client, seeded):
    r = client.post("/api/admin/users", headers=login(client, "admin@a.example.com"), json={
        "email": "x@b.example.com", "full_name": "Intruder", "password": "another-good-password",
        "organization_id": seeded["org_b"]})
    assert r.status_code == 403


def test_org_admin_creates_user_in_own_org_by_default(client, seeded):
    r = client.post("/api/admin/users", headers=login(client, "admin@a.example.com"), json={
        "email": "new@a.example.com", "full_name": "New Member", "password": "another-good-password"})
    assert r.status_code == 201
    assert r.json()["organization_id"] == seeded["org_a"]


def test_org_admin_creates_org_scoped_admin_not_platform_admin(client, seeded):
    r = client.post("/api/admin/users", headers=login(client, "admin@a.example.com"), json={
        "email": "deputy@a.example.com", "full_name": "Deputy", "password": "another-good-password", "role": "admin"})
    assert r.status_code == 201
    assert r.json()["organization_id"] == seeded["org_a"]


def test_member_cannot_list_users(client, seeded):
    assert client.get("/api/admin/users", headers=login(client, "alice@a.example.com")).status_code == 403


def test_org_admin_user_list_excludes_other_orgs(client, seeded):
    emails = {u["email"] for u in client.get("/api/admin/users", headers=login(client, "admin@a.example.com")).json()}
    assert "bob@b.example.com" not in emails
    assert "alice@a.example.com" in emails


def test_user_update_forbidden_across_orgs(client, seeded):
    from app.core.database import SessionLocal
    from app.models.entities import User
    db = SessionLocal()
    bob_id = db.query(User).filter(User.email == "bob@b.example.com").one().id
    db.close()
    r = client.patch(f"/api/admin/users/{bob_id}", headers=login(client, "admin@a.example.com"), json={"is_active": False})
    assert r.status_code == 403


def test_user_cannot_deactivate_self(client, seeded):
    headers = login(client, "platform@kaliti.example.com")
    me = client.get("/api/auth/me", headers=headers).json()
    r = client.patch(f"/api/admin/users/{me['id']}", headers=headers, json={"is_active": False})
    assert r.status_code == 400


def test_org_admin_cannot_change_org_activation(client, seeded):
    r = client.patch(f"/api/admin/organizations/{seeded['org_a']}",
                     headers=login(client, "admin@a.example.com"), json={"is_active": False})
    assert r.status_code == 200
    assert r.json()["is_active"] is True


def test_permission_change_is_audited(client, seeded):
    headers = login(client, "platform@kaliti.example.com")
    from app.core.database import SessionLocal
    from app.models.entities import User
    db = SessionLocal()
    alice_id = db.query(User).filter(User.email == "alice@a.example.com").one().id
    db.close()
    client.patch(f"/api/admin/users/{alice_id}", headers=headers, json={"role": "admin"})
    logs = client.get("/api/admin/audit-logs?action=permission", headers=headers).json()
    assert any(entry["action"] == "permission.change" and entry["target_id"] == str(alice_id) for entry in logs)
