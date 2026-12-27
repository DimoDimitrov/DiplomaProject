import os
from collections.abc import Callable, Iterator

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.external.ocr import OcrClient
from app.main import create_app

UNREACHABLE_DB = "postgresql+psycopg://nobody:nobody@127.0.0.1:1/nothing"


def fake_ocr(up: bool) -> OcrClient:
    def handle(request: httpx.Request) -> httpx.Response:
        if not up:
            raise httpx.ConnectError("OCR is down", request=request)
        return httpx.Response(200, json={"status": "ok"})

    return OcrClient("http://ocr", transport=httpx.MockTransport(handle))


@pytest.fixture
def make_client() -> Iterator[Callable[[str, bool], TestClient]]:
    clients: list[TestClient] = []

    def make(database_url: str, ocr_up: bool) -> TestClient:
        app = create_app(Settings(database_url=database_url, llm_provider="fake"))
        app.state.ocr = fake_ocr(ocr_up)
        client = TestClient(app)
        clients.append(client.__enter__())
        return client

    yield make
    for client in clients:
        client.__exit__(None, None, None)


@pytest.fixture
def database_url() -> str:
    url = os.environ.get("DATABASE_URL")
    if not url:
        pytest.skip("DATABASE_URL is not set")
    return url
