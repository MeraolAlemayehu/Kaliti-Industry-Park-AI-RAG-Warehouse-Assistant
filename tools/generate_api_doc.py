"""Regenerate docs/06-api-reference.md from the FastAPI routes. Run from backend/ with the venv active."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.main import app  # noqa: E402

PUBLIC = {"/api/health", "/api/auth/login", "/api/auth/password-reset/request",
          "/api/auth/password-reset/confirm", "/api/auth/invitations/accept"}
# Read operations from the OpenAPI schema, which covers every mounted router.
schema = app.openapi()
rows = []
for path, ops in schema["paths"].items():
    for method, op in ops.items():
        if method not in {"get", "post", "put", "patch", "delete"}:
            continue
        access = "Public" if path in PUBLIC else "Authenticated"
        tag = (op.get("tags") or ["-"])[0]
        rows.append((path, method.upper(), access, tag))
out = ["# API Reference", "",
       "Generated from the application's OpenAPI schema by `tools/generate_api_doc.py`. Interactive docs are served at `/docs` in development.", "",
       "| Method | Path | Access | Module |", "|---|---|---|---|"]
out += [f"| {m} | `{p}` | {a} | {t} |" for p, m, a, t in sorted(rows)]
out += ["", "## Access rules", "",
        "- **Authenticated**: requires `Authorization: Bearer <token>`.",
        "- **Admin routes** require `role=admin`. Organization administrators are restricted to their own organization.",
        "- Errors use `{\"detail\": \"...\"}`. Throttled login returns HTTP 429.", ""]
Path(__file__).resolve().parents[1].joinpath("docs/06-api-reference.md").write_text("\n".join(out))
print(len(rows), "endpoints documented")
