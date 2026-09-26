# Project Charter

## Purpose
An AI knowledge assistant for Kaliti Industry Park, Ethiopia. Authorized staff upload warehouse and organizational documents, then ask questions in natural language. Answers are grounded in those documents, cite their sources, and say so plainly when the documents do not contain the answer.

## Scope
**In scope:** authentication and account lifecycle, organizations and users, document upload and processing (PDF, DOCX, TXT, CSV), permission-filtered retrieval, cited answers, conversations, dashboard, audit log, and administration.

**Out of scope for this release:** operational integration with any existing Kaliti system, OCR of scanned PDFs, mobile native apps, and any assumption about Kaliti's warehouse layout or organizational structure. Categories and settings are configurable, and development data is clearly labelled as sample data.

## Success criteria
1. A user never receives text from another organization's private documents, in answers, citations, or previews.
2. Every answer that uses documents includes sources, and an unanswerable question returns an explicit "insufficient information" response.
3. The system runs on PostgreSQL with pgvector, with schema changes managed by migrations.
4. Automated tests cover authorization and isolation, and they pass on the production database engine.

## Current status
See `docs/02-requirements.md` for per-requirement status and `README.md` for the honest summary of what is verified and what is not.

## Key assumptions
- Users have email addresses and can receive mail (for reset and invitation links).
- A supported LLM and embedding provider will be chosen and paid for by Kaliti. No provider has been selected or called yet.
- A single application instance is acceptable for the first deployment.

## Stakeholders
Platform administrator (Kaliti IT), organization administrators, members (warehouse and operations staff), and Kaliti management as the reviewing sponsor.
