from fastapi import FastAPI, HTTPException, Request

from app.engine import OcrEngine, StubEngine
from app.schemas import RecognizeResponse

MAX_IMAGE_BYTES = 20 * 1024 * 1024
SIGNATURES = (b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")  # JPEG, PNG

app = FastAPI(title="Protocol Scanner OCR", version="0.1.0")
engine: OcrEngine = StubEngine()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/v1/recognize",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"image/png": {}, "image/jpeg": {}},
        }
    },
)
async def recognize(request: Request) -> RecognizeResponse:
    """Send one JPG or PNG image as the raw request body (max 20 MB)."""
    image = bytearray()
    async for chunk in request.stream():
        image += chunk
        if len(image) > MAX_IMAGE_BYTES:
            raise HTTPException(413, "Image is larger than 20 MB")
    # Check the bytes, not the Content-Type header, which the client controls.
    if not image.startswith(SIGNATURES):
        raise HTTPException(415, "Only JPG and PNG images are accepted")
    return engine.recognize(bytes(image))
