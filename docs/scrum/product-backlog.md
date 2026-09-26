# Product Backlog

Generated from `tools/generate_backlog.py`. Status reflects the code in this repository, verified by tests where marked Done.

| Status | Count |
|---|---|
| Done | 42 |
| Partial | 6 |
| Todo | 15 |

## E1: Foundation, tooling & DevOps

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-001 | As a developer, I want a monorepo with backend and frontend folders, so that both can be developed and released together. | Must | 2 | - | Done | 1 |
| S-002 | As a developer, I want configuration loaded from environment variables, so that secrets stay out of source code. | Must | 2 | S-001 | Done | 1 |
| S-003 | As a DevOps engineer, I want Docker images and a Compose file for the full stack, so that the system runs the same everywhere. | Must | 5 | S-001 | Partial | 2 |
| S-004 | As a developer, I want continuous integration that runs tests and builds, so that regressions are caught on every change. | Must | 3 | S-001 | Partial | 2 |

## E2: Authentication & account management

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-005 | As a user, I want to sign in with email and password, so that I can access my workspace. | Must | 3 | S-002 | Done | 3 |
| S-006 | As a user, I want my password stored as a salted hash, so that a database leak does not reveal passwords. | Must | 2 | S-005 | Done | 3 |
| S-007 | As a user, I want to reset a forgotten password by email, so that I can regain access without an administrator. | Must | 5 | S-005 | Done | 6 |
| S-008 | As an administrator, I want to invite people by email, so that only authorized staff get accounts. | Must | 5 | S-005 | Done | 6 |
| S-009 | As a user, I want my sign-in attempts limited, so that password guessing is slowed down. | Must | 3 | S-005 | Done | 7 |
| S-010 | As a user, I want to edit my profile and change my password, so that I control my account. | Should | 3 | S-005 | Done | 7 |

## E3: Organization & user administration

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-011 | As a platform administrator, I want to create and manage organizations, so that each tenant has its own space. | Must | 3 | S-005 | Done | 4 |
| S-012 | As an organization administrator, I want to manage my own members, so that my team's access is under my control. | Must | 5 | S-011 | Done | 4 |
| S-013 | As a platform administrator, I want to deactivate an organization, so that a tenant can be suspended. | Should | 2 | S-011 | Done | 5 |
| S-014 | As an administrator, I want to change a user's role, so that responsibilities can be reassigned. | Must | 2 | S-012 | Done | 5 |
| S-015 | As an administrator, I want to search and filter users, so that large teams are manageable. | Should | 2 | S-012 | Partial | 8 |
| S-016 | As a platform administrator, I want a formal role and permission matrix editor, so that permissions can be configured without code. | Could | 8 | S-014 | Todo | 22 |

## E4: Document management

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-017 | As a member, I want to upload PDF, DOCX, TXT, and CSV files, so that my documents can be searched. | Must | 5 | S-005 | Done | 5 |
| S-018 | As a member, I want uploads validated for type, size, and content, so that unsafe or corrupt files are rejected. | Must | 3 | S-017 | Done | 5 |
| S-019 | As a member, I want to upload several files at once, so that I can add a batch of procedures quickly. | Should | 2 | S-017 | Done | 5 |
| S-020 | As a member, I want to browse, search, and filter documents, so that I can find what I need. | Must | 3 | S-017 | Done | 8 |
| S-021 | As a member, I want to see a document's details and indexed sections, so that I can verify what the assistant reads. | Should | 3 | S-020 | Done | 8 |
| S-022 | As a member, I want to delete documents I own, so that outdated material is removed. | Must | 2 | S-017 | Done | 5 |
| S-023 | As an organization member, I want to keep my organization's documents private, so that other tenants never see them. | Must | 3 | S-017 | Done | 5 |
| S-024 | As an administrator, I want to publish park-wide shared documents, so that common rules reach everyone. | Should | 2 | S-023 | Done | 5 |
| S-025 | As a member, I want to upload a new version of a document, so that the assistant uses the current text. | Should | 5 | S-017 | Todo | 14 |
| S-026 | As a member, I want to preview PDF and DOCX files in the browser, so that I can check them without downloading. | Could | 5 | S-021 | Todo | 14 |

## E5: Document processing pipeline

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-027 | As the system, I want to extract text from each supported format, so that every file becomes searchable. | Must | 5 | S-017 | Done | 6 |
| S-028 | As the system, I want text cleaned and split into overlapping chunks, so that retrieval returns focused passages. | Must | 3 | S-027 | Done | 6 |
| S-029 | As the system, I want processing to run in the background, so that large files do not block users. | Must | 3 | S-017 | Done | 6 |
| S-030 | As a member, I want to see each document's processing status and error, so that I know when it is ready. | Must | 2 | S-029 | Done | 6 |
| S-031 | As the system, I want to generate semantic embeddings with a real model, so that answers match meaning, not just words. | Must | 8 | S-028 | Partial | 9 |
| S-032 | As the system, I want embeddings stored in PostgreSQL with pgvector, so that similarity search runs in the database. | Must | 5 | S-031 | Done | 9 |
| S-033 | As the system, I want OCR for scanned PDFs, so that image-only pages become searchable. | Could | 8 | S-027 | Todo | 16 |

## E6: RAG engine

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-034 | As a member, I want answers to use only documents I am allowed to read, so that confidential material stays protected. | Must | 5 | S-023 | Done | 10 |
| S-035 | As a member, I want each answer to cite its sources, so that I can verify it against the original. | Must | 3 | S-034 | Done | 10 |
| S-036 | As a member, I want the assistant to say when documents lack the answer, so that it never invents operational facts. | Must | 3 | S-034 | Done | 10 |
| S-037 | As the system, I want retrieved document text treated as untrusted data, so that a malicious file cannot hijack the assistant. | Must | 3 | S-034 | Done | 10 |
| S-038 | As a member, I want the assistant to use recent conversation turns, so that follow-up questions make sense. | Should | 3 | S-035 | Done | 11 |
| S-039 | As an administrator, I want retrieval depth and relevance threshold configurable, so that quality can be tuned. | Should | 2 | S-034 | Done | 11 |
| S-040 | As an administrator, I want a live LLM connected and verified, so that answers are generated rather than extracted. | Must | 5 | S-031 | Partial | 9 |
| S-041 | As the team, we want an evaluation set of questions with expected sources, so that answer quality is measured. | Should | 5 | S-040 | Todo | 12 |

## E7: AI chat experience

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-042 | As a member, I want to ask questions in a chat interface, so that I get answers in natural language. | Must | 5 | S-035 | Done | 11 |
| S-043 | As a member, I want my conversations saved, so that I can return to them later. | Must | 3 | S-042 | Done | 11 |
| S-044 | As a member, I want to rename or delete a conversation, so that my history stays organized. | Should | 2 | S-043 | Done | 12 |
| S-045 | As a member, I want to copy an answer and retry a failed question, so that I can reuse results and recover from errors. | Should | 2 | S-042 | Done | 12 |
| S-046 | As a member, I want suggested starter questions, so that I know what the assistant can answer. | Could | 1 | S-042 | Done | 12 |
| S-047 | As a member, I want answers to stream token by token, so that long answers feel responsive. | Could | 5 | S-040 | Todo | 20 |

## E8: Dashboard, audit & administration

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-048 | As an administrator, I want a dashboard of real counts, so that I can see the state of the system. | Must | 3 | S-020 | Done | 8 |
| S-049 | As an administrator, I want an audit log of security-relevant actions, so that activity can be investigated. | Must | 3 | S-005 | Done | 7 |
| S-050 | As an administrator, I want audit entries to omit document and question text, so that the log itself is not a data leak. | Must | 2 | S-049 | Done | 7 |
| S-051 | As an administrator, I want system settings editable in the interface, so that I do not need a developer to change them. | Could | 5 | S-002 | Todo | 21 |
| S-052 | As an administrator, I want usage monitoring charts over time, so that capacity can be planned. | Could | 5 | S-048 | Todo | 23 |

## E9: Security hardening

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-053 | As the system, I want passwords hashed with a slow key-derivation function, so that stolen hashes are expensive to crack. | Must | 2 | S-006 | Done | 3 |
| S-054 | As the system, I want every endpoint to enforce authorization on the server, so that the frontend cannot be bypassed. | Must | 5 | S-005 | Done | 4 |
| S-055 | As the security owner, I want a penetration test before go-live, so that unknown weaknesses are found. | Must | 8 | S-054 | Todo | 24 |
| S-056 | As the system, I want rate limiting shared across all API instances, so that throttling works when scaled out. | Should | 5 | S-009 | Todo | 22 |
| S-057 | As the system, I want uploaded files encrypted at rest, so that stored documents are protected. | Should | 5 | S-017 | Todo | 22 |

## E10: Quality, documentation & release

| ID | User story | Priority | Points | Depends on | Status | Sprint |
|---|---|---|---|---|---|---|
| S-058 | As a team, we want documentation for users, developers, architecture, and deployment, so that anyone can operate the system. | Must | 5 | S-001 | Done | 1 |
| S-059 | As a team, we want a live deployment verified end to end, so that release readiness is proven. | Must | 5 | S-003 | Todo | 25 |
| S-060 | As a user, I want the application to work on phones and tablets, so that staff on the floor can use it. | Must | 5 | S-046 | Partial | 13 |
| S-061 | As a user, I want accessible, keyboard-friendly screens, so that the application meets accessibility expectations. | Should | 5 | S-060 | Todo | 13 |
| S-062 | As a team, we want browser end-to-end tests of key workflows, so that UI regressions are caught. | Should | 5 | S-060 | Todo | 15 |
| S-063 | As a team, we want a user acceptance test with Kaliti staff, so that the product fits real operations. | Must | 3 | S-059 | Todo | 26 |

## Technical tasks, bugs, research, and documentation

- **T-01** Research: choose a production LLM and embedding provider, measure cost and quality (Spike, 3 points, Sprint 9).
- **B-01** Bug template and triage workflow in GitHub Issues (Sprint 2).
- **D-01** Keep `docs/` synchronized with each merged story (Ongoing; Definition of Done).
