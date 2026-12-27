from fastapi.testclient import TestClient

from app.main import MAX_IMAGE_BYTES, app
from app.schemas import RecognizeResponse

client = TestClient(app)
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 64


def test_health() -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_png_returns_lines() -> None:
    response = client.post("/v1/recognize", content=PNG, headers={"Content-Type": "image/png"})
    assert response.status_code == 200
    result = RecognizeResponse.model_validate(response.json())
    assert result.engine == "stub"
    assert result.lines
    for line in result.lines:
        assert len(line.box) == 4
        assert 0 <= line.confidence <= 1


def test_jpg_is_accepted() -> None:
    assert client.post("/v1/recognize", content=JPG).status_code == 200


def test_wrong_file_type() -> None:
    response = client.post("/v1/recognize", content=b"%PDF-1.7 not an image")
    assert response.status_code == 415


def test_empty_body() -> None:
    assert client.post("/v1/recognize", content=b"").status_code == 415


def test_file_too_large() -> None:
    response = client.post("/v1/recognize", content=PNG + b"\x00" * MAX_IMAGE_BYTES)
    assert response.status_code == 413
