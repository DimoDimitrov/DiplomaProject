# 0001: Technology stack

- Status: accepted
- Date: 2026-12-27

## Context

The project is a bachelor diploma: one developer, a fixed deadline, and a defence where every part
must be explained. The detection method is still being tested in a separate study
(`experimentation/`), so the stack must keep the LLM, the OCR engine and web search replaceable.
Documents come from real students, so personal data must be controlled in one place.

## Decision

| Part | Choice | Why |
| --- | --- | --- |
| Frontend | Next.js 16 (App Router), React 19, TypeScript 5, Tailwind 4, npm | Common and well documented. TypeScript stays at 5 because `openapi-typescript` 7 needs it. |
| Interface languages | next-intl, Bulgarian (default) and English | The users are Bulgarian teachers; English for the defence and for foreign staff. Message files keep all visible text in one place. |
| Backend | Python 3.13, FastAPI, Pydantic, uv | The LLM and OCR libraries are in Python. Pydantic validates LLM output. Python 3.13 because PaddlePaddle has no wheels for 3.14. |
| Database | PostgreSQL 18, SQLAlchemy 2.1 (async), Alembic, `psycopg` 3 | One database for data, jobs and progress events, so no Redis or Celery. `psycopg` is the only driver, for both async and migrations. |
| Agent | LangGraph, with LangSmith tracing from stage 4 | Fixed-step graphs for analysis, a tool-using agent for chat. LangSmith shows each step of a run. Changed on 2026-12-28; at first LangSmith was not used. Off by default. Traces keep the full text, including names. |
| LLM | `fake` (default), `google`, `ollama`, chosen by settings | `fake` makes everything work without a key. The first model to test is Gemini Helium, which is not final, so only `app/external/llm.py` knows the provider. LangChain's `BaseChatModel` is the shared interface. |
| OCR | Separate FastAPI service, never an LLM | OCR engines (PaddleOCR, TrOCR) are large and pin their own OpenCV, so they get their own dependencies. An LLM would "correct" the student's text and change their style. |
| Web search | TinyFish, behind a swappable interface (later) | Search and page reading in one service. |
| Live progress | Server-Sent Events (later) | One-way updates are enough; simpler than WebSockets. |
| Running it | Docker Compose, one command | The same setup on any machine. Code is synced into containers with `--watch`, which avoids slow file watching on Windows drives. |
| Checks | Ruff, mypy strict, pytest; ESLint, Prettier, Vitest; GitHub Actions | Fast, standard tools. Committed API types checked in CI keep the frontend and backend in step. |

## Consequences

- The backend and its database tests run in Linux containers, because async `psycopg` doesn't work
  with the default Windows event loop.
- The OCR service must never get another `opencv-*` package.
- Gemini Helium takes `thinking_level`, not a token budget, and gets no `temperature` or `top_p`.
- PostgreSQL is published on host port 5433, because port 5432 is often taken by a local install.
