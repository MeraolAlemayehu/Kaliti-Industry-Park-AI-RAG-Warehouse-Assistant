# Definition of Ready and Definition of Done

## Definition of Ready (a story may enter a sprint when all are true)
- Written as "As a [user], I want [functionality], so that [business value]."
- Acceptance criteria are testable and listed.
- Priority, story points, epic, and dependencies are set.
- Dependencies are Done, or explicitly scheduled earlier.
- Security and data-exposure implications are noted (organization isolation, personal data, audit).
- Design direction exists for any user-facing change.

## Definition of Done (a story is Done when all are true)
- Code merged through a pull request that uses the template.
- Acceptance criteria verified by automated tests where feasible.
- Backend tests pass on PostgreSQL and SQLite. Frontend typecheck and build pass.
- Any schema change has a migration, and `alembic check` shows no drift.
- Authorization and organization isolation checked for every new endpoint.
- No sensitive content in logs or audit entries.
- Affected documentation in `docs/` updated.
- Reviewed by at least one other person.
