# Deployment

**Status:** the Dockerfiles and Compose file are written but have not been built or run, because Docker was not available in the build environment. Treat them as untested until `docker compose up --build` succeeds on a machine with Docker.

## Local run without Docker (verified)
```bash
# 1. PostgreSQL 16 with pgvector, and a database named kaliti
# 2. Backend
cd backend
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # set DATABASE_URL, JWT_SECRET, POSTGRES_PASSWORD as needed
alembic upgrade head
KALITI_ADMIN_PASSWORD='choose-a-strong-password' python scripts/create_platform_admin.py admin@example.com "Platform Admin"
uvicorn app.main:app --host 0.0.0.0 --port 8000
# 3. Frontend (new terminal)
cd frontend
npm ci
NEXT_PUBLIC_API_URL=http://localhost:8000/api npm run build
npm run start                 # serves on http://localhost:3000
```

## Docker (to be verified)
```bash
cp backend/.env.example backend/.env    # edit values first
export POSTGRES_PASSWORD='a-strong-password'
docker compose up --build
docker compose exec backend python scripts/create_platform_admin.py admin@example.com "Platform Admin"
```
The backend entrypoint runs `alembic upgrade head` before starting, so the schema matches the code.

## Before production
1. Set `ENVIRONMENT=production`. Auto-create of tables is disabled in any other value.
2. Replace `JWT_SECRET` with at least 32 random characters. The application does not yet refuse to start with the default value, so check this manually.
3. Set `EMAIL_BACKEND=smtp` with real SMTP settings. Console mode writes reset links to the log.
4. Put the services behind HTTPS at a reverse proxy, and set security headers there.
5. Decide on backups for PostgreSQL and the uploads volume, and test a restore.
6. Choose and configure an LLM and an embedding provider, then run a quality check on sample questions before users rely on answers.
