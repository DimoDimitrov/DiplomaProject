# Protocol Scanner

A bachelor diploma project. A teacher uploads a student protocol, course task or course project, in
Bulgarian or English, typed or handwritten. For each part of the document the system reports two
separate things: **signs of AI writing** and **matches with other sources** (plagiarism). It gives
evidence, never a verdict or a guilt percentage.

**Status:** foundation only. The services start, talk to each other and show their state on one
page. Upload, detection, plagiarism checks and chat are not built yet. What comes next is in
[docs/development-plan.md](docs/development-plan.md). See also
[docs/architecture.md](docs/architecture.md) and [docs/decisions/](docs/decisions/).

## What you need

- Git
- [Docker Desktop](https://www.docker.com/products/docker-desktop/), running
- For working on the code outside containers: [uv](https://docs.astral.sh/uv/) and Node.js 24

No API keys are needed. By default the app uses a fake LLM.

## Start it

```sh
git clone https://github.com/DimoDimitrov/DiplomaProject.git
cd DiplomaProject/project
docker compose up --build --watch
```

The first build takes a few minutes. Then open <http://localhost:3000>. It shows the database,
the OCR service and the LLM setting, in Bulgarian (`/bg`) or English (`/en`).

| Service    | URL                                  |
| ---------- | ------------------------------------ |
| Frontend   | http://localhost:3000                |
| Backend    | http://localhost:8000/docs           |
| OCR        | http://localhost:8001/docs           |
| PostgreSQL | `localhost:5433`, user and password `scanner` |

PostgreSQL is published on host port **5433**, so it doesn't clash with a local PostgreSQL on 5432.

`--watch` copies your code changes into the running containers. Leave it out for a plain start.
Stop everything with `Ctrl+C` or `docker compose down`. Add `-v` to also delete the database **and all stored files**.

### Settings

Everything works without a `.env` file. To change a setting, copy `project/.env.example` to
`project/.env` and edit it. For example, to use a local Ollama model (Ollama runs on Windows,
outside Docker):

```sh
LLM_PROVIDER=ollama
LLM_MODEL=qwen3:8b
```

With `LLM_PROVIDER=google` you must also set `GOOGLE_API_KEY`, or the backend refuses to start.
Never commit `.env`.

## Test it

```sh
# in project/, with the containers running
docker compose exec backend pytest
docker compose exec ocr pytest

# lint and type checks: in project/src/backend and project/src/ocr
uv run ruff check . && uv run ruff format --check . && uv run mypy .

# frontend: in project/src/frontend (npm install first)
npm run lint && npm run format:check && npm run typecheck && npm test && npm run build
```

Run the backend tests in the container. Async `psycopg` doesn't work with the default Windows event
loop. Locally, `uv run pytest -m "not db"` runs the tests that don't need PostgreSQL.

CI (GitHub Actions) runs all of this on every push and pull request.

## Repository layout

```
.github/workflows/ci.yml   CI
docs/                      architecture and decision records
experimentation/           the detection study (local only, not in git)
project/compose.yaml       all services
project/src/backend/       FastAPI + PostgreSQL + LLM
project/src/ocr/           OCR service
project/src/frontend/      Next.js
```

`AGENTS.md` has the working rules for AI coding assistants. Humans should read it too.
