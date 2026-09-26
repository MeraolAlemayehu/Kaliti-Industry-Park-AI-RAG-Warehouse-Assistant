# Requirements and Status

Status key: **Done** = implemented and covered by automated tests. **Partial** = implemented with a stated gap. **Todo** = not started.

## Functional requirements

| ID | Requirement | Status | Notes |
|---|---|---|---|
| FR-01 | Login and logout | Done | Logout clears the token in the browser. Tokens are not revoked server-side. |
| FR-02 | Password reset by email | Done | Single-use, 2-hour, hashed tokens. Console email in development. |
| FR-03 | Invitation-based registration | Done | Single-use, 72-hour, hashed tokens. Open self-registration is intentionally absent. |
| FR-04 | Profile management and password change | Done | Password change requires the current password. |
| FR-05 | Organizations: create, edit, activate, deactivate | Done | Only platform administrators create and (de)activate organizations. |
| FR-06 | Users: create, update, deactivate, assign role and organization | Done | Organization administrators are limited to their own organization. |
| FR-07 | Search and filter users | Partial | Search by name or email and filter by role and status are in the API. The UI supports search only. |
| FR-08 | Role and permission matrix editor | Todo | Roles are fixed to `admin` and `member`. |
| FR-09 | Upload PDF, DOCX, TXT, CSV; multiple files | Done | Up to 20 files per request. |
| FR-10 | Validate type, size, content signature, encoding | Done | Magic-byte checks for PDF and DOCX; UTF-8 for TXT and CSV. |
| FR-11 | Document list, search, filter, detail, delete | Done | |
| FR-12 | Categories, descriptions, ownership, visibility | Done | |
| FR-13 | Version management | Partial | A version number is stored, but uploading a replacement version is not built. |
| FR-14 | Processing status and error reporting | Done | Status polls every 3 seconds in the UI while processing. |
| FR-15 | Background processing | Done | FastAPI background tasks; a worker queue is recommended for scale. |
| FR-16 | Document preview | Todo | The detail page shows indexed sections, not a rendered preview. |
| FR-17 | Semantic retrieval with pgvector | Partial | Implemented and tested on PostgreSQL. Quality depends on a real embedding model, which has not been run. |
| FR-18 | Permission filtering before LLM context | Done | Enforced in SQL. Tested with cross-organization queries. |
| FR-19 | Citations with answers | Done | |
| FR-20 | Insufficient-context detection | Done | When no authorized passage clears the relevance threshold, the LLM is not called. |
| FR-21 | Conversation history and follow-ups | Done | Recent turns are included in the prompt context. |
| FR-22 | Rename, delete, copy, retry, suggested questions | Done | |
| FR-23 | Streaming responses | Todo | Responses arrive as one block. |
| FR-24 | Real LLM generation | Partial | Integration code exists. It has never been called because no credentials are available. |
| FR-25 | Dashboard from database | Done | Counts are scoped to the caller's organization. |
| FR-26 | Audit log of required events | Done | Login, user and org changes, uploads, deletions, permission changes, AI queries. |
| FR-27 | System settings editor | Todo | Settings are configured through environment variables only. |
| FR-28 | Usage monitoring over time | Todo | Current counts only. |

## Non-functional requirements

| ID | Requirement | Status |
|---|---|---|
| NFR-01 | Passwords hashed with a slow KDF | Done (PBKDF2-SHA256, 390,000 iterations) |
| NFR-02 | Authorization enforced on the server only | Done |
| NFR-03 | Login throttling | Partial: per-process in memory, 5 attempts per 15 minutes per account |
| NFR-04 | Runs on PostgreSQL 16 with pgvector | Done (tests and migration verified in this environment) |
| NFR-05 | Schema versioned with migrations | Done (Alembic; upgrade, downgrade, and drift check verified) |
| NFR-06 | Containerized deployment | Written, not built (Docker unavailable in build environment) |
| NFR-07 | Responsive layout | Partial: responsive classes applied; not tested in a browser |
| NFR-08 | Accessible UI | Partial: labels, focus rings, and alerts with roles; no audit with an accessibility tool yet |
| NFR-09 | Automated CI | Written, not run on GitHub |
| NFR-10 | Encryption of stored files | Todo |
