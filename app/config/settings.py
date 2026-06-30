from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables and/or a .env file.
    Provides validation and default values.
    """
    ENVIRONMENT: str = Field(default="development")
    PORT: int = Field(default=8000)
    HOST: str = Field(default="0.0.0.0")

    # External API Configuration
    EXTERNAL_API_BASE_URL: str = Field(default="https://jsonplaceholder.typicode.com")
    API_TIMEOUT_SECONDS: float = Field(default=5.0)

    # Resiliency and Caching Configuration
    CACHE_TTL_SECONDS: int = Field(default=60)
    MAX_RETRIES: int = Field(default=3)
    RETRY_BACKOFF_FACTOR: float = Field(default=2.0)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

# Create a singleton instance of Settings to use across the application
settings = Settings()
