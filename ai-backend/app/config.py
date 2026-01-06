import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    API_KEY: str = os.getenv("API_KEY", "default-insecure-key-change-me")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    # Models
    MODEL_MAIN: str = "llama3"
    MODEL_CODING: str = "codellama"
    MODEL_INTENT: str = "phi3"
    
    # Timeout settings
    OLLAMA_TIMEOUT: int = 60  # seconds

settings = Settings()
