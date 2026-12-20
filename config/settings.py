
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Anthropic configuration
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"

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
    smtp_to_email: str = "reddynaveenreddy1994@gmail.com,pboveen@gmail.com,maligesrikanth@gmail.com,bharathkumar.7777@gmail.com"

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
