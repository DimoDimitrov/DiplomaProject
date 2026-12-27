from typing import Protocol

from app.schemas import Line, RecognizeResponse


class OcrEngine(Protocol):
    def recognize(self, image: bytes) -> RecognizeResponse: ...


class StubEngine:
    """Fixed answer, no model. Real engines are chosen by a separate test."""

    def recognize(self, image: bytes) -> RecognizeResponse:
        return RecognizeResponse(
            engine="stub",
            width=1240,
            height=1754,
            lines=[
                Line(
                    text="Протокол № 3",
                    box=[(10, 12), (220, 12), (220, 40), (10, 40)],
                    kind="printed",
                    language="bg",
                    confidence=0.98,
                ),
                Line(
                    text="Laboratory work: measuring resistance",
                    box=[(10, 60), (480, 60), (480, 88), (10, 88)],
                    kind="handwritten",
                    language="en",
                    confidence=0.71,
                ),
            ],
        )
