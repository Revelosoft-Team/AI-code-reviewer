
import logging
import os

from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)


class Settings(BaseSettings):

    # Anthropic configuration
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"

    # Optional LangSmith observability (disabled unless explicitly enabled).
    langsmith_tracing: bool = False
    langsmith_api_key: str = ""
    langsmith_project: str = "ai-code-reviewer"
    langsmith_endpoint: str = "https://api.smith.langchain.com"

    # GitHub configuration
    github_app_id: str = ""
    github_private_key_path: str = "./private-key.pem"
    github_webhook_secret: str = ""
    github_token: str = ""

    

    # Email configuration
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_to_email: str = ""

    # Application configuration
    app_env: str = "development"
    database_url: str = (
        "sqlite+aiosqlite:///./code_reviewer.db"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()


def configure_langsmith_tracing() -> bool:
    """Enable LangSmith tracing only when explicitly configured.

    Traces can contain prompts and pull-request code. Keep tracing opt-in
    so source code is not sent to an external observability service by
    default.
    """
    if not settings.langsmith_tracing:
        return False

    if not settings.langsmith_api_key.strip():
        logger.warning(
            "LangSmith tracing is enabled but LANGSMITH_API_KEY is missing. "
            "Tracing will remain disabled."
        )
        return False

    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGSMITH_API_KEY"] = settings.langsmith_api_key.strip()
    os.environ["LANGSMITH_PROJECT"] = settings.langsmith_project.strip() or "ai-code-reviewer"
    os.environ["LANGSMITH_ENDPOINT"] = settings.langsmith_endpoint.strip() or "https://api.smith.langchain.com"

    logger.info(
        "LangSmith tracing enabled for project '%s'.",
        os.environ["LANGSMITH_PROJECT"],
    )
    return True


LANGSMITH_TRACING_ENABLED = configure_langsmith_tracing()
