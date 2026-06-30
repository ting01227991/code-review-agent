from fastapi import APIRouter, Query

from app.config import get_settings
from app.services.llm_client import LLMClient
from app.services.llm_status import build_llm_status


router = APIRouter(prefix="/api/llm", tags=["llm"])


@router.get("/status")
def llm_status(probe: bool = Query(False, description="Whether to make a real test call to the configured LLM API.")):
    settings = get_settings()
    client = LLMClient(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        model=settings.llm_model,
        provider=settings.llm_provider,
        chat_path=settings.llm_chat_path,
        auth_header=settings.llm_auth_header,
        auth_scheme=settings.llm_auth_scheme,
        extra_headers=settings.llm_extra_headers,
        mock_mode=settings.llm_mock_mode,
        require_api_key=settings.llm_require_api_key,
        timeout_seconds=settings.llm_timeout_seconds,
        temperature=settings.llm_temperature,
    )
    return build_llm_status(client, probe=probe)
