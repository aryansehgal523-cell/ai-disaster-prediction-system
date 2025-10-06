from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Wildfire & Flood Prediction System"
    VERSION: str = "1.0.0"
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Database
    DATABASE_URL: str = "sqlite:///./disaster_prediction.db"
    
    # External APIs
    OPENWEATHER_API_KEY: Optional[str] = None
    MAPBOX_ACCESS_TOKEN: Optional[str] = None
    GOOGLE_EARTH_ENGINE_KEY: Optional[str] = None
    
    # ML Model Configuration
    MODEL_PATH: str = "models/"
    WILDFIRE_MODEL_NAME: str = "wildfire_predictor_v1.pth"
    FLOOD_MODEL_NAME: str = "flood_predictor_v1.pth"
    
    # Data Configuration
    DATA_PATH: str = "data/"
    SATELLITE_DATA_PATH: str = "data/satellite/"
    WEATHER_DATA_PATH: str = "data/weather/"
    
    # Cache Configuration
    REDIS_URL: str = "redis://localhost:6379"
    CACHE_TTL: int = 3600  # 1 hour
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Ensure directories exist
Path(settings.MODEL_PATH).mkdir(exist_ok=True)
Path(settings.DATA_PATH).mkdir(exist_ok=True)
Path(settings.SATELLITE_DATA_PATH).mkdir(parents=True, exist_ok=True)
Path(settings.WEATHER_DATA_PATH).mkdir(parents=True, exist_ok=True)