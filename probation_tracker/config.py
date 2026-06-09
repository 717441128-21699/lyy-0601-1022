from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "人力资源试用期跟进服务"
    
    DATABASE_URL: str = "sqlite:///./probation.db"
    
    REMIND_DAYS_BEFORE_EXPIRY: int = 7
    ABNORMAL_SCORE_THRESHOLD: float = 60.0
    
    class Config:
        case_sensitive = True


settings = Settings()
