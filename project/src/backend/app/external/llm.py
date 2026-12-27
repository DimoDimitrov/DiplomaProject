"""The only place that knows which LLM provider is used. Everything else sees BaseChatModel."""

from langchain_core.language_models import BaseChatModel
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from app.config import Settings


def create_chat_model(settings: Settings) -> BaseChatModel:
    if settings.llm_provider == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI

        # No temperature/top_p: Gemini Helium reportedly ignores them.
        return ChatGoogleGenerativeAI(
            model=settings.llm_model,
            api_key=settings.google_api_key,
            thinking_level=settings.llm_thinking_level,
        )
    if settings.llm_provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(model=settings.llm_model, base_url=settings.ollama_base_url)
    return FakeListChatModel(responses=["This is a fake LLM response."])
