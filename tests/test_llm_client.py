"""Tests for src/llm_client.py using a fake client. No real API call is made."""
from types import SimpleNamespace

import pytest
from openai import OpenAIError

from src.errors import LLMConfigError, LLMError
from src.llm_client import DEFAULT_MODEL, call_llm, get_client

MESSAGES = [{"role": "user", "content": "hello"}]


class FakeCompletions:
    """Stands in for client.chat.completions and records every call."""

    def __init__(self, content="reply", error=None):
        self.content = content
        self.error = error
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        message = SimpleNamespace(content=self.content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def make_client(content="reply", error=None):
    completions = FakeCompletions(content, error)
    return SimpleNamespace(chat=SimpleNamespace(completions=completions)), completions


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    """Remove settings that could leak in from a real .env file."""
    for name in ("OPENAI_API_KEY", "OPENAI_BASE_URL", "MODEL_NAME", "LLM_TIMEOUT", "LLM_TEMPERATURE"):
        monkeypatch.delenv(name, raising=False)


# --- get_client ---------------------------------------------------------------

def test_missing_api_key_raises_config_error():
    with pytest.raises(LLMConfigError, match="OPENAI_API_KEY"):
        get_client()


def test_config_error_is_a_kind_of_llm_error():
    assert issubclass(LLMConfigError, LLMError)


def test_client_uses_timeout_and_base_url_from_environment(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("LLM_TIMEOUT", "12")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://example.test/api/v1")
    client = get_client()
    assert client.timeout == 12.0
    assert str(client.base_url).startswith("https://example.test/api/v1")


# --- call_llm: success --------------------------------------------------------

def test_reply_text_is_returned():
    client, _ = make_client("the answer")
    assert call_llm(MESSAGES, client=client) == "the answer"


def test_messages_are_passed_to_the_model():
    client, completions = make_client()
    call_llm(MESSAGES, client=client)
    assert completions.calls[0]["messages"] == MESSAGES


def test_default_model_is_used_when_not_configured():
    client, completions = make_client()
    call_llm(MESSAGES, client=client)
    assert completions.calls[0]["model"] == DEFAULT_MODEL


def test_model_name_comes_from_environment(monkeypatch):
    monkeypatch.setenv("MODEL_NAME", "some/other-model")
    client, completions = make_client()
    call_llm(MESSAGES, client=client)
    assert completions.calls[0]["model"] == "some/other-model"


def test_temperature_is_only_sent_when_configured(monkeypatch):
    client, completions = make_client()
    call_llm(MESSAGES, client=client)
    assert "temperature" not in completions.calls[0]

    monkeypatch.setenv("LLM_TEMPERATURE", "0.2")
    call_llm(MESSAGES, client=client)
    assert completions.calls[1]["temperature"] == 0.2


# --- call_llm: failures -------------------------------------------------------

def test_api_error_becomes_llm_error():
    client, _ = make_client(error=OpenAIError("rate limit"))
    with pytest.raises(LLMError, match="LLM request failed: rate limit"):
        call_llm(MESSAGES, client=client)


@pytest.mark.parametrize("content", ["", "   \n", None])
def test_empty_reply_becomes_llm_error(content):
    client, _ = make_client(content)
    with pytest.raises(LLMError, match="empty"):
        call_llm(MESSAGES, client=client)


def test_missing_api_key_is_reported_when_no_client_is_given():
    with pytest.raises(LLMConfigError):
        call_llm(MESSAGES)