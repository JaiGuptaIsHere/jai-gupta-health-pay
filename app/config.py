from pydantic_settings import BaseSettings
from typing import Literal

class Settings(BaseSettings):
    # API Keys
    openai_api_key: str
    anthropic_api_key: str | None = None
    
    # LLM Config
    llm_provider: Literal["openai", "anthropic"] = "openai"
    model_name: str = "gpt-4-turbo-preview"
    
    # App Config
    app_name: str = "SuperClaims"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Limits
    max_file_size_mb: int = 10
    max_files: int = 10
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()