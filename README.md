# Kaliti Industry Park AI RAG Warehouse Assistant

An AI knowledge assistant for authorized warehouse and organizational documents. Answers come only from documents the user is allowed to read, and each answer cites its sources.

## What is verified

- **Backend:** 77 automated tests pass on both SQLite and PostgreSQL 16 with pgvector.
- **Database:** Alembic migration applies, passes a drift check, rolls back, and reapplies on PostgreSQL.
- **Live API:** invitation, document upload and processing, cited answer, and password reset tested over HTTP.
- **Frontend:** TypeScript check and production build pass (15 routes); routes served with `next start`.

## What is not verified

- Real LLM and embedding providers: never called (no credentials). Answers in the default mode are extracted passages, not generated text.
- Docker images and Compose: written, not built.
- GitHub Actions CI: written, not run.
- Browser-level UI behavior, responsive layout, accessibility: not tested.

Full status per requirement: `docs/02-requirements.md`. Limitations: `docs/05-security.md` and `docs/03-architecture.md`.

## Quick start

See `docs/08-deployment.md` for the verified local run (PostgreSQL, backend, frontend) and the unverified Docker path.

## Documentation

| Document | Purpose |
|---|---|
| `docs/01-project-charter.md` | Purpose, scope, success criteria |
| `docs/02-requirements.md` | Functional and non-functional requirements with status |
| `docs/03-architecture.md` | Components, request path, design decisions |
| `docs/04-database.md` | Tables, constraints, migrations |
| `docs/05-security.md` | Controls and known gaps |
| `docs/06-api-reference.md` | Generated endpoint list |
| `docs/07-testing.md` | Results and coverage |
| `docs/08-deployment.md` | Local and Docker deployment |
| `docs/09-user-guide.md` | For staff and administrators |
| `docs/10-developer-guide.md` | Layout and contribution rules |
| `docs/scrum/` | Backlog, 26-sprint roadmap, GitHub Projects CSV, DoR/DoD, risks |

## Repository

```
backend/    FastAPI, SQLAlchemy, Alembic, pytest
frontend/   Next.js, React, TypeScript, Tailwind
docs/       Documentation and Scrum artifacts
tools/      Generators for the backlog and API reference
.github/    CI workflow, issue and pull request templates
docker-compose.yml
```

## Not yet built

Password reset and invitations are built; these are not: role and permission matrix editor, document version upload, streaming answers, OCR, file encryption at rest, and a shared rate-limit store. See `docs/02-requirements.md` for the full list.