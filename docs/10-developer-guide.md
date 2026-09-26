# Developer Guide

## Layout
```
backend/app/api/          HTTP routers (auth, admin, documents, chat, dashboard) and dependencies
backend/app/core/         settings, database session, security, tokens, rate limiting
backend/app/models/       SQLAlchemy entities and the portable embedding type
backend/app/services/     access rules, audit, ingestion, email
backend/app/rag/          embedding/LLM providers and the RAG engine
backend/app/document_processing/  extraction, cleaning, chunking
backend/migrations/       Alembic environment and versions
backend/tests/            pytest suites
frontend/app/             Next.js App Router pages (public and (app) group)
frontend/components/      shared UI primitives
frontend/lib/             API client and auth context
tools/                    generators for the backlog and API reference
docs/                     this documentation and Scrum artifacts
.github/                  CI workflow, issue and PR templates
```

## Rules for contributors
- Every new route must enforce authorization in the backend. Do not rely on hiding a button.
- Any query over documents must go through `readable_documents_query` or `get_readable_document`.
- Never write document text, question text, tokens, or passwords to logs or audit details.
- Schema changes require an Alembic migration. Run `alembic check` before opening a pull request.
- Run both test databases before merging.

## Adding a provider
Implement `embed(texts)` or `complete(system, user)` in `backend/app/rag/providers.py`, and select it in `get_embedding_provider` or `get_llm_provider` based on settings.

## Regenerating generated docs
```bash
python tools/generate_backlog.py        # backlog, sprint roadmap, GitHub Projects CSV
cd backend && python ../tools/generate_api_doc.py   # API reference
```
