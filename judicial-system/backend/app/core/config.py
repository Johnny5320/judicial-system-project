"""应用配置"""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    APP_NAME: str = "安置帮教智能台账系统"
    DEBUG: bool = False
    SECRET_KEY: str = "change-this-to-a-random-string-in-production"
    DATABASE_URL: str = "sqlite:///./data.db"

    # JWT
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # 文件上传
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE_MB: int = 10

    # OCR
    OCR_ENGINE: str = "rapidocr"
    OCR_MAX_PAGES: int = 10
    OCR_SCALE: float = 1.5

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

# 确保上传目录存在
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
