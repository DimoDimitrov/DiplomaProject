import asyncio
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.db.session import get_session
from app.external.ocr import OcrClient
from app.external.storage import FileStorage

router = APIRouter()

ServiceState = Literal["up", "down"]
TIMEOUT_SECONDS = 2


class LlmInfo(BaseModel):
    provider: str
    model: str


class Health(BaseModel):
    database: ServiceState
    ocr: ServiceState
    storage: ServiceState
    llm: LlmInfo


async def _database_is_up(session: AsyncSession) -> bool:
    try:
        await asyncio.wait_for(session.execute(text("SELECT 1")), TIMEOUT_SECONDS)
    except Exception:  # any failure (refused, timeout, auth) means "down"
        return False
    return True


@router.get("/health")
async def health(
    request: Request, session: Annotated[AsyncSession, Depends(get_session)]
) -> Health:
    settings: Settings = request.app.state.settings
    ocr: OcrClient = request.app.state.ocr
    storage: FileStorage = request.app.state.storage
    db_up, ocr_up = await asyncio.gather(_database_is_up(session), ocr.is_up())
    return Health(
        database="up" if db_up else "down",
        ocr="up" if ocr_up else "down",
        storage="up" if storage.is_up() else "down",
        llm=LlmInfo(provider=settings.llm_provider, model=settings.llm_model),
    )
