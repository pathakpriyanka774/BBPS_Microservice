from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from urllib.parse import quote_plus
import os
from dotenv import load_dotenv
load_dotenv()


safe_password = quote_plus(os.getenv("DB_PASSWORD", ""))

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Application Configuration
    APP_NAME: str = "BBPS Payment Gateway API"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database Configuration (PostgreSQL with async)
    DB_DRIVER: str = "postgresql+asyncpg"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "bbpsdb"
    DB_USERNAME: str = "bbpsuser"
    DB_PASSWORD: str
    
    DB_DSN: str = f"postgresql+asyncpg://{os.getenv('DB_USERNAME')}:{safe_password}@{os.getenv('DB_HOST')}:{int(os.getenv('DB_PORT',0))}/{os.getenv('DB_NAME')}"

    # Alternative: Full Database URL
    DATABASE_URL: Optional[str] = None

    # Redis (for caching and rate limiting)
    REDIS_URL: str = "redis://localhost:6379/0"
    # REDIS_PASSWORD:str

    # BBPS API Configuration
    BBPS_BASE_URL: str
    BBPS_AGENT_ID: str
    BBPS_API_KEY: str
    BBPS_SECRET: str

    # CCAvenue Encryption
    ACCESS_CODE: str
    INSTITUTE_ID: str
    VERSION: str = "1.0"
    CCA_ENCRYPTION_KEY: str

    # API Security (JWT)
    SECRET_KEY: str = "default-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS Configuration
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8080"
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: str = "*"
    CORS_ALLOW_HEADERS: str = "*"

    # File Upload Configuration
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    # Security
    ALLOWED_HOSTS: str = "*"
    TRUST_PROXY_HEADERS: bool = True

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60

    def get_database_url(self) -> str:
        """Construct PostgreSQL async database URL."""
        if self.DATABASE_URL:
            return self.DATABASE_URL

        # PostgreSQL async URL for asyncpg driver
        return (
            f"{self.DB_DRIVER}://{self.DB_USERNAME}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    @property
    def cors_origins_list(self) -> list:
        """Convert CORS_ORIGINS string to list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    
    @property
    def AGENT_ID(self) -> str:
        """Get BBPS Agent ID."""
        return self.BBPS_AGENT_ID

settings = Settings()


