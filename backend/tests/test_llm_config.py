import os

from app.config import load_env_file
from app.services.llm_client import LLMClient


def test_load_env_file_sets_llm_values(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(
            [
                "LLM_PROVIDER=deepseek",
                "LLM_BASE_URL=https://api.deepseek.com/v1",
                "LLM_MODEL=deepseek-chat",
                "LLM_API_KEY=sk-test",
                "LLM_MOCK_MODE=false",
            ]
        ),
        encoding="utf-8",
    )
    for key in ["LLM_PROVIDER", "LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY", "LLM_MOCK_MODE"]:
        monkeypatch.delenv(key, raising=False)

    load_env_file(env_file)

    assert os.getenv("LLM_PROVIDER") == "deepseek"
    assert os.getenv("LLM_BASE_URL") == "https://api.deepseek.com/v1"
    assert os.getenv("LLM_MODEL") == "deepseek-chat"
    assert os.getenv("LLM_API_KEY") == "sk-test"
    assert os.getenv("LLM_MOCK_MODE") == "false"


def test_llm_client_builds_provider_endpoint_headers_and_payload(monkeypatch):
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": "[]"}}]}

    def fake_post(url, headers, json, timeout):
        captured["url"] = url
        captured["headers"] = headers
        captured["json"] = json
        captured["timeout"] = timeout
        return FakeResponse()

    import httpx

    monkeypatch.setattr(httpx, "post", fake_post)
    client = LLMClient(
        api_key="sk-provider",
        base_url="https://api.deepseek.com/v1",
        model="deepseek-chat",
        chat_path="/chat/completions",
        auth_header="X-API-Key",
        auth_scheme="",
        temperature=0.1,
        timeout_seconds=12,
    )

    result = client.chat([{"role": "user", "content": "hi"}])

    assert result == "[]"
    assert captured["url"] == "https://api.deepseek.com/v1/chat/completions"
    assert captured["headers"]["X-API-Key"] == "sk-provider"
    assert captured["headers"]["Content-Type"] == "application/json"
    assert captured["json"]["model"] == "deepseek-chat"
    assert captured["json"]["temperature"] == 0.1
    assert captured["timeout"] == 12


def test_llm_client_can_call_local_openai_compatible_api_without_key():
    client = LLMClient(
        api_key="",
        base_url="http://127.0.0.1:11434/v1",
        model="qwen2.5-coder",
        mock_mode="false",
        require_api_key=False,
    )

    assert client.mock_mode is False
