from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.api import health
from app.config import Settings
from app.db.session import create_engine
from app.external.ocr import OcrClient
from app.external.storage import FileStorage


def create_app(settings: Settings | None = None) -> FastAPI:
    """Run with `uvicorn --factory app.main:create_app`. Fails at startup on bad settings."""
    settings = settings or Settings()
    engine = create_engine(settings.database_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        yield
        await app.state.ocr.aclose()
        await engine.dispose()

    app = FastAPI(title="Protocol Scanner", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.sessionmaker = async_sessionmaker(engine, expire_on_commit=False)
    app.state.ocr = OcrClient(settings.ocr_base_url)
    app.state.storage = FileStorage(settings.storage_dir)
    app.include_router(health.router, prefix="/api")
    return app
