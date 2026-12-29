# Architecture

## Services

```mermaid
flowchart LR
    browser([Teacher's browser])
    subgraph compose [Docker Compose]
        frontend["frontend<br/>Next.js :3000"]
        backend["backend<br/>FastAPI :8000"]
        ocr["ocr<br/>FastAPI :8001"]
        db[("db<br/>PostgreSQL :5432")]
    end
    ollama["Ollama<br/>(on Windows host)"]
    google["Google Gemini API"]
    search["TinyFish web search<br/>(later)"]

    browser -->|"pages and /api/*"| frontend
    frontend -->|"/api/* forwarded"| backend
    backend --> db
    backend -->|"app/external/storage.py"| files[("file-data volume")]
    backend -->|"app/external/ocr.py"| ocr
    backend -.->|"app/external/llm.py"| ollama
    backend -.->|"app/external/llm.py"| google
    backend -.-> search
```

| Service    | Role |
| ---------- | ---- |
| `frontend` | Next.js. All visible text comes from `messages/bg.json` and `messages/en.json`. It forwards `/api/*` to the backend, so the browser talks to one origin and no CORS setup is needed. |
| `backend`  | FastAPI. The only service that uses the database or an LLM. Every call that leaves it goes through `app/external/`. |
| `ocr`      | Image in, lines of text out (with box, printed or handwritten, language, confidence). Knows nothing about documents or users. It has its own dependencies, because OCR engines bring heavy, conflicting packages. |
| `db`       | PostgreSQL 18. The schema is managed by Alembic. The backend container runs `alembic upgrade head` before it starts. |
| `file-data` | Docker volume with the bytes of every file, mounted only into the backend; the database holds the facts. Files are never overwritten. Scaling to several pods (Kubernetes) would need a shared filesystem instead. |

Ollama runs directly on Windows (it needs the GPU) and is reached at
`http://host.docker.internal:11434`.

## What exists now

- `GET /api/health`: checks the database, the OCR service and the file storage (2 seconds each) and returns the LLM
  provider and model names. It always answers 200 and marks a failing service as `down`.
- `POST /v1/recognize` on the OCR service, backed by a `StubEngine` that returns fixed lines.
- `create_chat_model(settings)` returns a LangChain `BaseChatModel` for `fake`, `google` or
  `ollama`. Nothing else in the app knows which provider is used.
- The frontend status page, refreshed every 5 seconds.

## Planned data flow

1. Upload; extract the text; OCR any images.
2. Remove names and student numbers (in `app/external/`, before anything leaves the backend).
3. Split into questions or subsections, which the teacher confirms.
4. A reasoning LLM marks signs of AI writing with exact quotes, parsed into Pydantic models.
5. Code checks that the quotes exist and applies a points scheme (plain code, not a prompt).
6. Plagiarism check: uploaded documents, cited sources, a local Wikipedia index, then web search.
7. Report: evidence per part, no verdict.

Steps 4 to 7 will be a LangGraph graph with fixed steps, run by a worker process from the backend
image, with a jobs table in PostgreSQL. Progress events are saved in the database and streamed with
Server-Sent Events, so a dropped connection can continue. The chat about a report will be a
separate LangGraph agent with tools.

## API types

The backend's OpenAPI schema is exported to `frontend/openapi.json`, and `openapi-typescript`
generates `frontend/src/lib/api/schema.d.ts` from it. The frontend calls the backend through
`openapi-fetch` with those types. Both files are committed. CI regenerates them and fails if they
differ.
