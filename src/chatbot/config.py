"""Application configuration management"""
from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    """Application settings"""
    APP_NAME: str = "AI-Chatbot"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    API_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:kumar@localhost:5432/chatbot"
    
    # Google Gemini API Key (ADD THIS)
    GEMINI_API_KEY: str = ""
    
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

# Debug (remove after testing)
print(f"Gemini API Key loaded: {'YES' if settings.GEMINI_API_KEY else 'NO'}")