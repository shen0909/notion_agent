"""
Configuration module for Notion AI Agent.
Loads environment variables using Pydantic Settings.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """

    # Notion API Configuration
    notion_api_key: str = Field(
        ...,
        description="Notion Integration Token",
        alias="NOTION_API_KEY"
    )

    # LLM Configuration
    llm_api_key: str = Field(
        default="",
        description="API Key for LLM provider (OpenAI, Anthropic) - optional for Google",
        alias="LLM_API_KEY"
    )

    google_api_key: str = Field(
        default="",
        description="Google API Key for Gemini",
        alias="GOOGLE_API_KEY"
    )

    llm_provider: str = Field(
        default="google",
        description="LLM Provider (openai, anthropic, google)",
        alias="LLM_PROVIDER"
    )

    llm_model: str = Field(
        default="gemini-2.5-flash",
        description="Model name to use",
        alias="LLM_MODEL"
    )

    llm_temperature: float = Field(
        default=0.7,
        description="Temperature for LLM responses",
        alias="LLM_TEMPERATURE"
    )

    llm_max_tokens: int = Field(
        default=2000,
        description="Maximum tokens for LLM responses",
        alias="LLM_MAX_TOKENS"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# Global settings instance
_settings = None


def get_settings() -> Settings:
    """
    Get or create the global settings instance.

    Returns:
        Settings: The application settings
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
