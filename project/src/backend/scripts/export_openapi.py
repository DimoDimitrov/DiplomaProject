"""Write the backend OpenAPI schema to the frontend.

Run from src/backend: uv run python -m scripts.export_openapi
"""

import json
from pathlib import Path

from app.config import Settings
from app.main import create_app

OUTPUT = Path(__file__).resolve().parents[2] / "frontend" / "openapi.json"

# The schema doesn't depend on settings; the database is never contacted here.
app = create_app(Settings(database_url="postgresql+psycopg://unused@localhost/unused"))
OUTPUT.write_text(
    json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
)
print(f"Wrote {OUTPUT}")
