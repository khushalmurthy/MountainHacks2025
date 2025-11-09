"""
Configuration settings for the application.
"""
import os
from typing import Optional

try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings

class Settings(BaseSettings):
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "3D Body Reconstruction API"
    
    # File Storage
    UPLOAD_DIR: str = "uploads"
    VIDEO_DIR: str = "uploads/videos"
    MODEL_DIR: str = "uploads/models"
    CLOTHING_DIR: str = "uploads/clothing"
    BASELINE_MODEL_DIR: str = "models"
    
    # Processing Settings
    MAX_VIDEO_SIZE_MB: int = 500
    MAX_IMAGE_SIZE_MB: int = 50
    SUPPORTED_VIDEO_FORMATS: list = [".mp4", ".mov", ".avi", ".mkv"]
    SUPPORTED_IMAGE_FORMATS: list = [".jpg", ".jpeg", ".png", ".webp"]
    
    # 3D Reconstruction Settings
    FRAME_EXTRACTION_INTERVAL: int = 30  # Extract every Nth frame (increased for speed)
    MIN_FRAMES_FOR_RECONSTRUCTION: int = 10  # Reduced minimum frames
    MAX_FRAMES_TO_PROCESS: int = 30  # Maximum frames to process (for speed)
    FRAME_RESIZE_WIDTH: int = 640  # Resize frames for faster processing
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

# Create necessary directories
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.VIDEO_DIR, exist_ok=True)
os.makedirs(settings.MODEL_DIR, exist_ok=True)
os.makedirs(settings.CLOTHING_DIR, exist_ok=True)
os.makedirs(settings.BASELINE_MODEL_DIR, exist_ok=True)

