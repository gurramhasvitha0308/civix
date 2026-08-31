import os
from pydantic_settings import BaseSettings

default_db = "sqlite:////tmp/civix.db" if (os.getenv("VERCEL") or os.name != "nt") else "sqlite:///./civix.db"

class Settings(BaseSettings):
    PROJECT_NAME: str = "CIVIX"
    API_V1_STR: str = "/api/v1"
    
    # Database URL defaults to SQLite writable file (/tmp for Vercel Serverless)
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        default_db
    )
    
    # Minimum peer group size to compute statistically valid Z-scores
    MIN_PEER_GROUP_SIZE: int = 5
    
    # JWT Auth stub settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "civix-super-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 1 day

    class Config:
        case_sensitive = True

settings = Settings()
