import pytest
from pydantic import ValidationError

from curo.core.config import Settings, get_settings


@pytest.fixture(autouse=True)
def clear_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_defaults():
    s = Settings(_env_file=None)
    assert s.app_env == "dev"
    assert s.llm_provider == "gemini"
    assert s.top_k == 5


def test_env_override(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("TOP_K", "10")
    monkeypatch.setenv("GEMINI_API_KEY", "test-secret")

    s = get_settings()
    assert s.llm_provider == "ollama"
    assert s.top_k == 10
    assert "test-secret" not in str(s)
    assert s.gemini_api_key.get_secret_value() == "test-secret"


def test_invalid_top_k_raises(monkeypatch):
    monkeypatch.setenv("TOP_K", "999")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
