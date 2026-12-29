from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from tests.conftest import UNREACHABLE_DB

MakeClient = Callable[[str, bool], TestClient]


@pytest.mark.db
def test_everything_up(make_client: MakeClient, database_url: str) -> None:
    response = make_client(database_url, True).get("/api/health")
    assert response.status_code == 200
    body = response.json()
    body.pop("storage")  # depends on whether the test environment has the storage service
    assert body == {
        "database": "up",
        "ocr": "up",
        "llm": {"provider": "fake", "model": "gemini-helium"},
    }


@pytest.mark.db
def test_ocr_down(make_client: MakeClient, database_url: str) -> None:
    response = make_client(database_url, False).get("/api/health")
    assert response.status_code == 200
    assert response.json()["database"] == "up"
    assert response.json()["ocr"] == "down"


def test_database_down(make_client: MakeClient) -> None:
    response = make_client(UNREACHABLE_DB, True).get("/api/health")
    assert response.status_code == 200
    assert response.json()["database"] == "down"
    assert response.json()["ocr"] == "up"
