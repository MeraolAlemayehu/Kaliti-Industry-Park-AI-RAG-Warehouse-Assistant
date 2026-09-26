# Database

Schema is defined by SQLAlchemy models in `backend/app/models/entities.py` and versioned with Alembic in `backend/migrations/versions/`.

| Table | Purpose | Key constraints |
|---|---|---|
| `organizations` | Tenants | unique `name` |
| `users` | Accounts, role, organization, active flag | unique `email`; `organization_id` FK |
| `documents` | Uploaded files and metadata, visibility, status | `organization_id` FK (NULL = shared); `(organization_id, id)` unique |
| `document_versions` | Version history table (not yet used by the UI) | FK to documents, cascade delete |
| `document_chunks` | Text chunks and `VECTOR(1024)` embeddings | FK to documents, cascade delete |
| `conversations` | Per-user chat threads | FK to users |
| `messages` | Chat messages; assistant rows hold citations as JSON | FK to conversations, cascade delete |
| `audit_logs` | Security and activity events | FK to users (actor), indexed by action and time |
| `password_reset_tokens` | Hashed, expiring, single-use reset tokens | FK to users, cascade delete, unique hash |
| `invitations` | Hashed, expiring, single-use invitations | unique hash; FK to organizations and inviter |
| `system_settings` | Reserved for runtime settings (not yet used) | primary key `key` |

## Migrations
```bash
cd backend
alembic upgrade head        # apply
alembic downgrade base      # roll back everything (tested)
alembic revision --autogenerate -m "describe change"   # create the next migration
alembic check               # confirm the models and migrations agree
```
Verified in this environment: upgrade from empty, `alembic check` reports no drift, downgrade to base, and upgrade again.

## Indexes
Foreign keys and frequently filtered columns (email, organization, status, category, action, timestamps) are indexed. A vector index (HNSW) on `document_chunks.embedding` is **not yet created**. It should be added with a migration once the chunk count justifies it.
