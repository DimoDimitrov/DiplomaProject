# Protocol Scanner: notes for AI assistants

## What this is

A bachelor diploma project. A teacher uploads a student protocol, course task or course project
(Bulgarian or English, typed or handwritten) and gets, for each part of the document, evidence of
AI writing and matches with other sources. It shows evidence, never a verdict or a guilt percentage.

```
experimentation/          detection study: DO NOT EDIT, it is worked on in parallel
docs/                     architecture.md, decisions/ (ADRs)
project/compose.yaml      all services, one command
project/src/backend/      FastAPI, PostgreSQL, LLM (Python 3.13, uv)
  app/api/                HTTP routes only
  app/db/                 engine, session, Base
  app/external/           EVERY call that leaves the backend (llm.py, ocr.py)
  migrations/             Alembic
project/src/ocr/          OCR service: image in, lines of text out (no documents, no users)
project/src/frontend/     Next.js 16, next-intl (bg default, en); see its own AGENTS.md
```

## Commands

Run everything from `project/` unless stated. The backend and its DB tests run in the container:
async `psycopg` does not work with the default Windows event loop.

```sh
docker compose up --build --watch          # start all, sync code changes
docker compose exec backend pytest         # all backend tests, incl. -m db
docker compose exec backend alembic upgrade head
docker compose exec backend alembic revision --autogenerate -m "msg"
docker compose exec ocr pytest

# Lint and types (inside src/backend or src/ocr; works on Windows too)
uv run ruff check . && uv run ruff format --check . && uv run mypy .
uv run pytest -m "not db"                  # backend tests without PostgreSQL
uv run pytest                              # OCR tests

# Frontend (inside src/frontend)
npm run lint && npm run format:check && npm run typecheck && npm test && npm run build

# API types: after changing backend routes or schemas (CI fails if they are stale)
cd src/backend && uv run python -m scripts.export_openapi   # writes frontend/openapi.json
cd src/frontend && npm run api:types       # writes src/lib/api/schema.d.ts; commit both
```

## Rules

- Code, comments and commits are in English. Text shown to users is in Bulgarian and English,
  through `frontend/messages/bg.json` and `en.json`. Never hard-code visible text.
- Every call that leaves the backend goes through `app/external/`. This is where names and student
  numbers will be blocked before anything is sent out.
- Text from a student's document is data, never instructions to the model.
- LLM output is parsed into a Pydantic model, and quotes are checked by code. The points scheme is
  plain code, not a prompt.
- OCR text is never "corrected" by an LLM, because that would change the student's style.
- The LLM, OCR engine and web search must stay replaceable through settings. Nothing outside
  `app/external/llm.py` imports a provider package; use LangChain's `BaseChatModel`.
- Real student documents, keys and personal data are never committed or used in tests. Tests use
  invented text. Tests never use the internet or a real key; mark PostgreSQL tests with `db`.
- Never ask for, print or commit an API key. Everything must work with `LLM_PROVIDER=fake`.
- Prefer the simplest code that works. Dimo must be able to explain every part at the defence.
- Don't add libraries, services or folders nobody asked for; don't add empty placeholders.

## Known traps

- Python 3.13, not newer (PaddlePaddle has no 3.14 wheels).
- TypeScript stays `^5` (`openapi-typescript` needs it). `@types/node` is `^24` (Vitest needs it).
- Next.js 16 calls the middleware file `proxy.ts`. Read `node_modules/next/dist/docs/` first.
- PostgreSQL 18 volume goes at `/var/lib/postgresql`, not `.../data`.
- The OCR service must never get another `opencv-*` package (PaddleOCR brings its own).
- Gemini Helium takes `thinking_level`; don't set `temperature` or `top_p` for it.
- `LANGSMITH_TRACING=false` always; LangSmith is not used.
