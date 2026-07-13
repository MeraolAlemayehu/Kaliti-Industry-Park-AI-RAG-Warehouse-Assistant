"""Organization, user, and audit administration. Platform admins (admin role with no
organization) may manage everything; organization admins are limited to their own org."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.api.schemas import OrgIn, OrgOut, OrgUpdate, UserCreate, UserOut, UserUpdate
from app.core.database import get_db
from app.core.security import hash_password
from app.models.entities import AuditLog, Organization, User
from app.services.audit import log_event

router = APIRouter(prefix="/admin", tags=["admin"])


def _is_platform_admin(user: User) -> bool:
    return user.role == "admin" and user.organization_id is None


def _check_org_scope(actor: User, org_id: int | None) -> None:
    if _is_platform_admin(actor):
        return
    if org_id != actor.organization_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Outside your organization")


# ---- Organizations ----

@router.get("/organizations", response_model=list[OrgOut])
def list_orgs(
    q: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    actor: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    stmt = select(Organization)
    if not _is_platform_admin(actor):
        stmt = stmt.where(Organization.id == actor.organization_id)
    if q:
        stmt = stmt.where(Organization.name.ilike(f"%{q}%"))
    return db.execute(stmt.order_by(Organization.name).limit(limit).offset(offset)).scalars().all()


@router.post("/organizations", response_model=OrgOut, status_code=201)
def create_org(body: OrgIn, actor: User = Depends(require_admin), db: Session = Depends(get_db)):
    if not _is_platform_admin(actor):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only platform administrators create organizations")
    if db.query(Organization).filter(Organization.name == body.name).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Organization name already exists")
    org = Organization(name=body.name, description=body.description)
    db.add(org)
    db.flush()
    log_event(db, actor.id, "organization.create", "organization", org.id, {"name": org.name})
    db.commit()
    db.refresh(org)
    return org


@router.patch("/organizations/{org_id}", response_model=OrgOut)
def update_org(org_id: int, body: OrgUpdate, actor: User = Depends(require_admin), db: Session = Depends(get_db)):
    _check_org_scope(actor, org_id)
    org = db.get(Organization, org_id)
    if org is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Organization not found")
    changes = body.model_dump(exclude_unset=True)
    if not _is_platform_admin(actor):
        changes.pop("is_active", None)  # only platform admins may (de)activate tenants
    for field, value in changes.items():
        setattr(org, field, value)
    log_event(db, actor.id, "organization.update", "organization", org.id, {"fields": sorted(changes)})
    db.commit()
    db.refresh(org)
    return org


# ---- Users ----

@router.get("/users", response_model=list[UserOut])
def list_users(
    q: str | None = Query(default=None, max_length=200),
    role: str | None = Query(default=None, pattern="^(admin|member)$"),
    active: bool | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    actor: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    stmt = select(User)
    if not _is_platform_admin(actor):
        stmt = stmt.where(User.organization_id == actor.organization_id)
    if q:
        stmt = stmt.where(or_(User.email.ilike(f"%{q}%"), User.full_name.ilike(f"%{q}%")))
    if role:
        stmt = stmt.where(User.role == role)
    if active is not None:
        stmt = stmt.where(User.is_active == active)
    return db.execute(stmt.order_by(User.id).limit(limit).offset(offset)).scalars().all()


@router.post("/users", response_model=UserOut, status_code=201)
def create_user(body: UserCreate, actor: User = Depends(require_admin), db: Session = Depends(get_db)):
    if _is_platform_admin(actor):
        org_id = body.organization_id
    else:
        # Organization admins may only create users in their own organization.
        if body.organization_id not in (None, actor.organization_id):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Outside your organization")
        org_id = actor.organization_id
    email = body.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    user = User(
        email=email,
        full_name=body.full_name,
        password_hash=hash_password(body.password),
        role=body.role,
        organization_id=org_id,
    )
    db.add(user)
    db.flush()
    log_event(db, actor.id, "user.create", "user", user.id, {"role": user.role, "organization_id": org_id})
    db.commit()
    db.refresh(user)
    return user


@router.patch("/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, body: UserUpdate, actor: User = Depends(require_admin), db: Session = Depends(get_db)):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    _check_org_scope(actor, target.organization_id)
    changes = body.model_dump(exclude_unset=True)
    if "organization_id" in changes:
        _check_org_scope(actor, changes["organization_id"])
    if target.id == actor.id and changes.get("is_active") is False:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You cannot deactivate your own account")
    if "role" in changes or "organization_id" in changes:
        log_event(db, actor.id, "permission.change", "user", target.id, {
            k: changes[k] for k in ("role", "organization_id") if k in changes})
    for field, value in changes.items():
        setattr(target, field, value)
    db.commit()
    db.refresh(target)
    return target


# ---- Audit ----

@router.get("/audit-logs")
def audit_logs(
    action: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    actor: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    stmt = select(AuditLog).order_by(AuditLog.id.desc())
    if action:
        stmt = stmt.where(AuditLog.action.startswith(action))
    if not _is_platform_admin(actor):
        in_org = select(User.id).where(User.organization_id == actor.organization_id)
        stmt = stmt.where(AuditLog.actor_id.in_(in_org))
    rows = db.execute(stmt.limit(limit).offset(offset)).scalars().all()
    return [
        {"id": r.id, "actor_id": r.actor_id, "action": r.action, "target_type": r.target_type,
         "target_id": r.target_id, "details": r.details, "created_at": r.created_at}
        for r in rows
    ]
