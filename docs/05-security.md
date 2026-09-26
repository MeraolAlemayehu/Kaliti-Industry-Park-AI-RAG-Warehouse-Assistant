# Security

## Controls implemented
- **Authentication:** email and password. Passwords are hashed with PBKDF2-SHA256 at 390,000 iterations and a per-password random salt.
- **Tokens:** signed JWT (HS256) with a 60-minute lifetime. Users are reloaded on every request, so deactivation takes effect immediately.
- **Authorization:** role checks and organization scoping on every route. Tests confirm that members cannot reach admin routes and that organization administrators cannot act outside their organization.
- **Tenant isolation:** documents are filtered by organization in SQL. Retrieval never sees unauthorized chunks, and the LLM is never called with them. Tests verify this directly.
- **Shared documents:** only platform administrators publish them. Organization administrators cannot delete them.
- **Prompt injection:** retrieved text is wrapped as untrusted data, and the system prompt forbids following instructions in it. A test verifies the wrapping. This reduces the risk but does not eliminate it. A model can still be influenced by hostile text, so outputs should be treated as advice.
- **Upload validation:** extension allow-list, size limit, empty-file check, file signature check, and UTF-8 check. Files are stored under random names, not user-supplied ones.
- **Reset and invitations:** tokens are random (256 bits), stored as SHA-256 hashes, expire, and are single-use. Reset requests return the same response whether or not the account exists.
- **Login throttling:** 5 failed attempts per account per 15 minutes returns HTTP 429.
- **Audit:** logins (with success flag and client address), user and organization changes, permission changes, uploads, deletions, password events, and AI queries. Document text and question text are not stored in audit entries.
- **Secrets:** read from environment variables. `.env` is git-ignored. Development defaults are marked and must be replaced.

## Known gaps (not yet implemented)
- The JWT is kept in browser `localStorage`. This is readable by any script that runs in the page, so a cross-site scripting bug would expose it. Moving to an HTTP-only, secure, same-site cookie is the recommended fix.
- No server-side token revocation. Logout is client-side, so a stolen token remains valid until it expires (60 minutes).
- Login throttling is in memory and per process.
- Uploaded files are not encrypted at rest.
- No penetration test has been performed.
- No Content Security Policy or security headers are set by the application. They should be set at the reverse proxy.
- The default `JWT_SECRET` in code is for tests and development only. Production must refuse to start with it. This check is not yet implemented.
