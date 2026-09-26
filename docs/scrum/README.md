# Scrum artifacts

- `product-backlog.md`: epics, stories with acceptance-level summaries, priority, points, dependencies, status.
- `sprint-roadmap.md`: 26 two-week sprints (12 months), themes, and planned points.
- `backlog.csv`: import into GitHub Projects (Import from CSV, or via the GitHub CLI).
- `definition-of-ready-done.md`, `risk-register.md`.

Regenerate the backlog and roadmap with `python tools/generate_backlog.py` after editing the story list.

**Not yet done:** the backlog has not been created as GitHub Issues or a GitHub Project. That requires an authenticated GitHub account, which was not available here.
