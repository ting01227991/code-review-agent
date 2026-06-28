from typing import Any, Dict


def build_llm_status(client: Any, probe: bool = False) -> Dict[str, Any]:
    mode = "mock" if client.mock_mode else "api"
    status = {
        "mode": mode,
        "connection_status": "mock" if mode == "mock" else "not_tested",
        "provider": client.provider,
        "model": client.model,
        "base_url": client.base_url,
        "endpoint_url": client.endpoint_url,
        "api_key_configured": bool(client.api_key),
        "probe_message": "当前为 mock 模式，未调用真实大模型 API。"
        if mode == "mock"
        else "API 已配置，尚未执行连接测试。",
    }

    if mode == "mock" or not probe:
        return status

    try:
        client.chat(
            [
                {
                    "role": "user",
                    "content": "Ping. Reply with OK only.",
                }
            ]
        )
    except Exception as exc:
        status["connection_status"] = "error"
        status["probe_message"] = "大模型 API 调用失败：%s" % exc
        return status

    status["connection_status"] = "connected"
    status["probe_message"] = "大模型 API 调用成功。"
    return status
