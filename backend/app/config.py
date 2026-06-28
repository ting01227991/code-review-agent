import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR.parent


def load_env_file(path: Path, override: bool = False) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = _clean_env_value(value.strip())
        if not key:
            continue
        if override or key not in os.environ:
            os.environ[key] = value


def _clean_env_value(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    try:
        return float(value)
    except ValueError:
        return default


def env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    try:
        return int(value)
    except ValueError:
        return default


load_env_file(BACKEND_DIR / ".env")


@dataclass
class Settings:
    app_name: str = "CodeReview Agent"
    database_url: Optional[str] = None
    llm_provider: Optional[str] = None
    llm_api_key: Optional[str] = None
    llm_base_url: Optional[str] = None
    llm_model: Optional[str] = None
    llm_chat_path: Optional[str] = None
    llm_auth_header: Optional[str] = None
    llm_auth_scheme: Optional[str] = None
    llm_extra_headers: Optional[str] = None
    llm_mock_mode: Optional[str] = None
    llm_require_api_key: Optional[bool] = None
    llm_timeout_seconds: Optional[int] = None
    llm_temperature: Optional[float] = None
    github_token: Optional[str] = None
    gitlab_token: Optional[str] = None
    storage_dir: Path = BACKEND_DIR / "storage"
    uploads_dir: Path = BACKEND_DIR / "storage" / "uploads"
    reports_dir: Path = BACKEND_DIR / "storage" / "reports"
    knowledge_base_dir: Path = BASE_DIR / "knowledge_base"

    def __post_init__(self) -> None:
        self.database_url = self.database_url or os.getenv(
            "DATABASE_URL", "sqlite:///%s" % (BACKEND_DIR / "storage" / "code_review.db")
        )
        self.llm_provider = self.llm_provider or os.getenv("LLM_PROVIDER", "openai_compatible")
        self.llm_api_key = self.llm_api_key if self.llm_api_key is not None else os.getenv("LLM_API_KEY", "")
        self.llm_base_url = self.llm_base_url or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
        self.llm_model = self.llm_model or os.getenv("LLM_MODEL", "gpt-4o-mini")
        self.llm_chat_path = self.llm_chat_path or os.getenv("LLM_CHAT_PATH", "/chat/completions")
        self.llm_auth_header = self.llm_auth_header or os.getenv("LLM_AUTH_HEADER", "Authorization")
        self.llm_auth_scheme = self.llm_auth_scheme if self.llm_auth_scheme is not None else os.getenv("LLM_AUTH_SCHEME", "Bearer")
        self.llm_extra_headers = self.llm_extra_headers if self.llm_extra_headers is not None else os.getenv("LLM_EXTRA_HEADERS", "")
        self.llm_mock_mode = self.llm_mock_mode if self.llm_mock_mode is not None else os.getenv("LLM_MOCK_MODE", "auto")
        self.llm_require_api_key = (
            self.llm_require_api_key
            if self.llm_require_api_key is not None
            else env_bool("LLM_REQUIRE_API_KEY", True)
        )
        self.llm_timeout_seconds = self.llm_timeout_seconds or env_int("LLM_TIMEOUT_SECONDS", 60)
        self.llm_temperature = self.llm_temperature if self.llm_temperature is not None else env_float("LLM_TEMPERATURE", 0.2)
        self.github_token = self.github_token if self.github_token is not None else os.getenv("GITHUB_TOKEN", "")
        self.gitlab_token = self.gitlab_token if self.gitlab_token is not None else os.getenv("GITLAB_TOKEN", "")

    def ensure_directories(self) -> None:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)


def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    return settings
