from typing import Annotated, Literal

from pydantic import BaseModel, Field

Point = tuple[int, int]


class Line(BaseModel):
    text: str
    box: Annotated[list[Point], Field(min_length=4, max_length=4)]  # corners, clockwise
    kind: Literal["printed", "handwritten", "unknown"]
    language: Literal["bg", "en", "mixed", "unknown"]
    confidence: Annotated[float, Field(ge=0, le=1)]


class RecognizeResponse(BaseModel):
    engine: str
    width: int
    height: int
    lines: list[Line]
