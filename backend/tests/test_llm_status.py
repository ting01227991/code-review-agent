from app.services.llm_status import build_llm_status


class FakeClient:
    def __init__(self, mock_mode, chat_result="OK", error=None):
        self.mock_mode = mock_mode
        self.provider = "deepseek"
        self.model = "deepseek-chat"
        self.base_url = "https://api.deepseek.com/v1"
        self.endpoint_url = "https://api.deepseek.com/v1/chat/completions"
        self.api_key = "sk-test"
        self.error = error
        self.chat_result = chat_result

    def chat(self, messages):
        if self.error:
            raise self.error
        return self.chat_result


def test_llm_status_reports_mock_mode_without_probe():
    status = build_llm_status(FakeClient(mock_mode=True), probe=False)

    assert status["mode"] == "mock"
    assert status["connection_status"] == "mock"
    assert status["api_key_configured"] is True
    assert status["probe_message"] == "当前为 mock 模式，未调用真实大模型 API。"


def test_llm_status_reports_api_mode_not_tested_without_probe():
    status = build_llm_status(FakeClient(mock_mode=False), probe=False)

    assert status["mode"] == "api"
    assert status["connection_status"] == "not_tested"
    assert status["probe_message"] == "API 已配置，尚未执行连接测试。"


def test_llm_status_reports_connected_when_probe_succeeds():
    status = build_llm_status(FakeClient(mock_mode=False, chat_result="OK"), probe=True)

    assert status["mode"] == "api"
    assert status["connection_status"] == "connected"
    assert status["probe_message"] == "大模型 API 调用成功。"


def test_llm_status_reports_error_when_probe_fails():
    status = build_llm_status(FakeClient(mock_mode=False, error=RuntimeError("bad key")), probe=True)

    assert status["mode"] == "api"
    assert status["connection_status"] == "error"
    assert "bad key" in status["probe_message"]
