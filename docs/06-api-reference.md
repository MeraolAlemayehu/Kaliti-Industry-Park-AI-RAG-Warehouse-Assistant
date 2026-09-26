# API Reference

Generated from the application's OpenAPI schema by `tools/generate_api_doc.py`. Interactive docs are served at `/docs` in development.

| Method | Path | Access | Module |
|---|---|---|---|
| GET | `/api/admin/audit-logs` | Authenticated | admin |
| GET | `/api/admin/invitations` | Authenticated | admin |
| POST | `/api/admin/invitations` | Authenticated | admin |
| GET | `/api/admin/organizations` | Authenticated | admin |
| POST | `/api/admin/organizations` | Authenticated | admin |
| PATCH | `/api/admin/organizations/{org_id}` | Authenticated | admin |
| GET | `/api/admin/users` | Authenticated | admin |
| POST | `/api/admin/users` | Authenticated | admin |
| PATCH | `/api/admin/users/{user_id}` | Authenticated | admin |
| POST | `/api/auth/invitations/accept` | Public | auth |
| POST | `/api/auth/login` | Public | auth |
| GET | `/api/auth/me` | Authenticated | auth |
| PATCH | `/api/auth/me` | Authenticated | auth |
| POST | `/api/auth/password-reset/confirm` | Public | auth |
| POST | `/api/auth/password-reset/request` | Public | auth |
| POST | `/api/chat` | Authenticated | chat |
| GET | `/api/chat/conversations` | Authenticated | chat |
| DELETE | `/api/chat/conversations/{conversation_id}` | Authenticated | chat |
| GET | `/api/chat/conversations/{conversation_id}` | Authenticated | chat |
| PATCH | `/api/chat/conversations/{conversation_id}` | Authenticated | chat |
| GET | `/api/dashboard/stats` | Authenticated | dashboard |
| GET | `/api/documents` | Authenticated | documents |
| POST | `/api/documents` | Authenticated | documents |
| DELETE | `/api/documents/{document_id}` | Authenticated | documents |
| GET | `/api/documents/{document_id}` | Authenticated | documents |
| GET | `/api/documents/{document_id}/chunks` | Authenticated | documents |
| GET | `/api/health` | Public | system |

## Access rules

- **Authenticated**: requires `Authorization: Bearer <token>`.
- **Admin routes** require `role=admin`. Organization administrators are restricted to their own organization.
- Errors use `{"detail": "..."}`. Throttled login returns HTTP 429.
