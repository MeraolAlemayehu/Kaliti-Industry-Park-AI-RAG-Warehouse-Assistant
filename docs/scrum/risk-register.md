# Risk Register

Likelihood and impact are rated Low, Medium, or High.

| ID | Risk | L | I | Mitigation | Owner | Status |
|---|---|---|---|---|---|---|
| R-01 | Cross-organization data exposure through a missed query path | Low | High | Central access helpers; isolation tests; security review in every PR | Tech lead | Mitigated in code, needs pen test |
| R-02 | No LLM or embedding provider selected; answer quality unknown | High | High | Spike to choose provider; evaluation set (S-041) before launch | Product owner | Open |
| R-03 | Prompt injection through uploaded documents | Medium | High | Untrusted-data wrapping; no tools for the model; human review of answers | Security | Partially mitigated |
| R-04 | JWT in localStorage exposed to XSS | Medium | High | Move to HTTP-only cookies; enforce a strict CSP | Frontend lead | Open |
| R-05 | Docker and CI never executed on the target platform | Medium | Medium | Run compose and CI in the first sprint (S-003, S-004) | DevOps | Open |
| R-06 | Single-process background processing and in-memory throttling fail under scale | Medium | Medium | Queue (Redis + worker) and shared rate-limit store before multi-replica deploy | Backend lead | Open |
| R-07 | Scanned PDFs yield no text and are invisible to the assistant | High | Medium | Detect and report "no extractable text"; OCR story (S-033) | Backend lead | Partly mitigated: failure is reported |
| R-08 | Warehouse-specific terminology not understood | Medium | Medium | Evaluation with Kaliti staff documents; category and description fields | Product owner | Open |
| R-09 | Staff reliance on an answer without checking the source | Medium | High | Visible sources, explicit wording in the user guide, training | Operations | Open |
| R-10 | Personal data in uploaded documents retained without policy | Medium | Medium | Retention policy and deletion workflow before launch | Data protection | Open |
| R-11 | Email delivery not configured, so reset and invitations fail silently | Medium | Medium | Verify SMTP in staging; monitor send errors | DevOps | Open |
| R-12 | Scope larger than the 12-month plan | Medium | Medium | Buffer sprints 17–19; Could-priority items can slip | Scrum master | Open |
