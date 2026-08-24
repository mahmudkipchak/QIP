from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ==========================
    # Application
    # ==========================

    APP_NAME: str = "QIP"
    VERSION: str = "0.1"

    HOST: str = "127.0.0.1"
    PORT: int = 8000

    DEBUG: bool = True

    # ==========================
    # Provider timeouts
    # ==========================

    PROVIDER_TIMEOUT: float = 60.0
    LOCAL_PROVIDER_TIMEOUT: float = 120.0

    # ==========================
    # OpenAI
    # ==========================

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-5"

    # ==========================
    # Future Providers
    # ==========================

    GEMINI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""

    OLLAMA_URL: str = "http://localhost:11434"
    LMSTUDIO_URL: str = "http://localhost:1234/v1"
    LMSTUDIO_MODEL: str = "google/gemma-4-e4b"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
