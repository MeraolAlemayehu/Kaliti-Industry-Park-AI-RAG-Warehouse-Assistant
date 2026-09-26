# Architecture

```
Browser (Next.js, React, TypeScript, Tailwind)
        │  JSON over HTTPS, Bearer token
        ▼
FastAPI backend ──► Auth dependency ──► Routers (auth, admin, documents, chat, dashboard)
        │                                   │
        │                                   ├── services: access rules, audit, ingestion, email
        │                                   └── rag: retrieval → context → LLM → citations
        │
        ├──► PostgreSQL 16 + pgvector  (users, orgs, documents, chunks with VECTOR columns, conversations, audit)
        ├──► Local file storage        (uploaded originals, per-organization folders)
        └──► LLM / embedding provider  (mock by default; OpenAI-compatible when configured)
```

## Request path for a question
1. The auth dependency validates the JWT and reloads the user, rejecting inactive users and inactive organizations.
2. The RAG engine builds the set of document IDs the user may read: all shared documents, plus their organization's documents, filtered to status `ready`.
3. Similarity ranking runs in PostgreSQL over chunks restricted to that set. Only the top-K passages above the relevance threshold are kept.
4. If nothing qualifies, the response says the documents are insufficient, and the LLM is not called.
5. Otherwise passages are wrapped in labelled `<document>` blocks, marked as untrusted reference data. The system prompt forbids following instructions found in them.
6. The LLM answer and the citation list are stored in the conversation and returned.

## Document ingestion
Upload validates the file, stores it, and records a `pending` document. A background task extracts text, cleans it, splits it into overlapping chunks, embeds them in batches, replaces any previous chunks, and sets `ready` or `failed` with an error message.

## Key design decisions
- **Authorization in SQL, not in the UI.** Retrieval filters before ranking so unauthorized text cannot enter any prompt.
- **Portable embedding column.** pgvector on PostgreSQL; JSON on other engines, used only by the fast SQLite test suite.
- **Provider abstraction.** Embedding and LLM providers are interchangeable through environment variables.
- **Hashed one-time tokens.** Reset and invitation tokens are stored as SHA-256 hashes.

## Known architectural limits
- Background processing runs in the API process. Under load, move it to a queue such as Celery or RQ with Redis.
- Login throttling is per process. Behind several replicas it needs a shared store.
- Files are on local disk, so multiple backend replicas need shared storage or an object store.
