from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Agent Orchestrator"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = ""
    OPENAI_BASE_URL: str = ""
    TAVILY_API_KEY: str = ""
    DATABASE_URL: str = ""
    CHROMA_HOST: str = ""
    CHROMA_PORT: int = ''

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()