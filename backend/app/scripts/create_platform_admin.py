"""Create the first platform administrator. Usage:
    python scripts/create_platform_admin.py meraol@example.com "Full Name"
The password is read from the KALITI_ADMIN_PASSWORD environment variable or prompted, never passed as an argument."""
import getpass
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.core.database import SessionLocal, init_db  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.models.entities import User  # noqa: E402


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    email, name = sys.argv[1].lower(), sys.argv[2]
    password = os.environ.get("KALITI_ADMIN_PASSWORD") or getpass.getpass("Password (min 10 chars): ")
    if len(password) < 10:
        sys.exit("Password must be at least 10 characters.")
    init_db()
    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == email).first():
            sys.exit("A user with that email already exists.")
        db.add(User(email=email, full_name=name, password_hash=hash_password(password),
                    role="admin", organization_id=None))
        db.commit()
        print(f"Platform administrator created: {email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
