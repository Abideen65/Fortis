"""chat_stream must honour settings.max_output_tokens (E1 — fixes 2048-token silent truncation)."""
import asyncio

from core.config import settings
from engine import llama_engine


def _fake_state():
    return {
        "model": object(),
        "path": "x.gguf",
        "error": None,
        "loading": False,
        "offload_level": 0,
    }


def test_chat_stream_uses_settings_default_max_tokens(monkeypatch):
    """Without an explicit max_tokens, chat_stream uses settings.max_output_tokens."""
    seen = {}

    def fake_complete(llm, messages, temperature, max_tokens, stream=False):
        seen["max_tokens"] = max_tokens
        seen["stream"] = stream
        return iter(())

    monkeypatch.setattr(llama_engine, "_complete", fake_complete)
    monkeypatch.setattr(llama_engine, "ensure_loaded", lambda: None)
    monkeypatch.setattr(llama_engine, "_STATE", _fake_state())

    async def run():
        async for _ in llama_engine.chat_stream([{"role": "user", "content": "hi"}]):
            pass

    asyncio.run(run())
    assert seen.get("max_tokens") == settings.max_output_tokens, seen
    assert seen.get("stream") is True


def test_chat_stream_explicit_max_tokens_overrides(monkeypatch):
    """An explicit max_tokens argument overrides settings.max_output_tokens."""
    seen = {}

    def fake_complete(llm, messages, temperature, max_tokens, stream=False):
        seen["max_tokens"] = max_tokens
        return iter(())

    monkeypatch.setattr(llama_engine, "_complete", fake_complete)
    monkeypatch.setattr(llama_engine, "ensure_loaded", lambda: None)
    monkeypatch.setattr(llama_engine, "_STATE", _fake_state())

    async def run():
        async for _ in llama_engine.chat_stream(
            [{"role": "user", "content": "hi"}], max_tokens=1234
        ):
            pass

    asyncio.run(run())
    assert seen.get("max_tokens") == 1234, seen