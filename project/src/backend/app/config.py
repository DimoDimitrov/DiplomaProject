from pathlib import Path
from typing import Literal, Self

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Read from environment variables (names are case-insensitive)."""

    # Error messages must never echo the input: it contains the API key.
    model_config = SettingsConfigDict(hide_input_in_errors=True)

    database_url: str
    ocr_base_url: str = "http://localhost:8001"
    llm_provider: Literal["fake", "google", "ollama"] = "fake"
    llm_model: str = "gemini-helium"
    llm_thinking_level: Literal["minimal", "low", "medium", "high", "xhigh"] = "high"
    google_api_key: SecretStr = SecretStr("")
    ollama_base_url: str = "http://host.docker.internal:11434"
    storage_dir: Path = Path("/data/files")

    @model_validator(mode="after")
    def _require_google_key(self) -> Self:
        if self.llm_provider == "google" and not self.google_api_key.get_secret_value():
            raise ValueError("LLM_PROVIDER is 'google' but GOOGLE_API_KEY is not set")
        return self
