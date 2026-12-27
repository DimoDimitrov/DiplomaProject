import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama
from pydantic import SecretStr, ValidationError

from app.config import Settings
from app.external.llm import create_chat_model
from app.main import create_app

DB = "postgresql+psycopg://u:p@localhost/db"


def test_fake_is_default() -> None:
    assert isinstance(create_chat_model(Settings(database_url=DB)), FakeListChatModel)


def test_google() -> None:
    settings = Settings(
        database_url=DB, llm_provider="google", google_api_key=SecretStr("not-a-real-key")
    )
    model = create_chat_model(settings)
    assert isinstance(model, ChatGoogleGenerativeAI)
    assert model.model.endswith("gemini-helium")
    assert model.thinking_level == "high"


def test_ollama() -> None:
    settings = Settings(database_url=DB, llm_provider="ollama", llm_model="qwen3:8b")
    model = create_chat_model(settings)
    assert isinstance(model, ChatOllama)
    assert model.model == "qwen3:8b"


def test_google_without_key_fails_at_startup(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", DB)
    monkeypatch.setenv("LLM_PROVIDER", "google")
    monkeypatch.setenv("GOOGLE_API_KEY", "")
    with pytest.raises(ValidationError, match="GOOGLE_API_KEY is not set"):
        create_app()


def test_settings_errors_do_not_show_the_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", DB)
    monkeypatch.setenv("GOOGLE_API_KEY", "secret-key-123")
    monkeypatch.setenv("LLM_THINKING_LEVEL", "wrong")
    with pytest.raises(ValidationError) as error:
        Settings()
    assert "secret-key-123" not in str(error.value)
