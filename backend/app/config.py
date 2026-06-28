import os
from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR.parent


@dataclass
class Settings:
    app_name: str = "CodeReview Agent"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///%s" % (BACKEND_DIR / "storage" / "code_review.db"))
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    github_token: str = os.getenv("GITHUB_TOKEN", "")
    gitlab_token: str = os.getenv("GITLAB_TOKEN", "")
    storage_dir: Path = BACKEND_DIR / "storage"
    uploads_dir: Path = BACKEND_DIR / "storage" / "uploads"
    reports_dir: Path = BACKEND_DIR / "storage" / "reports"
    knowledge_base_dir: Path = BASE_DIR / "knowledge_base"

    def ensure_directories(self) -> None:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)


def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    return settings
