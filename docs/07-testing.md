# Testing

## Results (run in this environment)

| Check | Result |
|---|---|
| Backend tests, SQLite | **77 passed** |
| Backend tests, PostgreSQL 16 + pgvector | **77 passed** |
| Alembic: upgrade, drift check, downgrade, re-upgrade on PostgreSQL | Passed |
| Live API smoke test on PostgreSQL: invite, accept, upload, processing, cited answer, reset request | Passed |
| Frontend TypeScript check (`tsc --noEmit`) | Passed |
| Frontend production build (`next build`, 15 routes) | Passed |
| Frontend served with `next start`; key routes return HTTP 200 | Passed |

## What the backend tests cover
- **Authentication:** valid and invalid logins, unknown-email response parity, token requirements, deactivated accounts, password hashing.
- **Authorization:** member and organization-admin limits, cross-organization user and document access, self-deactivation block, permission-change audit.
- **Documents:** type, size, empty, signature, and encoding rejection; background processing; corrupt files marked `failed`; DOCX extraction; shared-document rules; deletion removes the file.
- **Processing:** whitespace and null cleaning, chunk size limits, overlap for oversized paragraphs, CSV flattening.
- **RAG:** citations, insufficient-context short-circuit (LLM not called), cross-organization chunks never reach the prompt, shared documents retrievable, deleted documents disappear, untrusted-data wrapping, title injection blocked, provider failure returns 503 and saves nothing.
- **Chat:** follow-up context, private conversations, rename and delete.
- **Accounts:** reset flow, single-use and expired tokens, hashed storage, reset throttling, profile and password change, login throttling and its reset, invitation flow, single-use and expired invitations, invitation scope.
- **Dashboard:** counts from the database and organization scoping.

## What is not tested
- **Real LLM and embedding providers.** Never called. Output quality is unknown.
- **Browser behavior.** No browser test runner is set up. Pages are compiled and served but not clicked through.
- **Responsive layout and accessibility** audits.
- **Load and concurrency.** Not measured.
- **Docker images** are not built.

## Running tests
```bash
cd backend && . .venv/bin/activate
python -m pytest -q tests                                   # SQLite
TEST_DATABASE_URL=postgresql+psycopg://user:pw@localhost:5432/kaliti_test python -m pytest -q tests   # PostgreSQL
cd ../frontend && npm run typecheck && npm run build
```
