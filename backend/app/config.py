"""
CogniSurv - Configuration
Settings loaded from environment variables.
Copy .env.example to .env before running.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database (optional - not required for demo)
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/cognisurvmap"

    # Redis cache (optional - not required for demo)
    REDIS_URL: str = "redis://localhost:6379"
    CACHE_TTL_SECONDS: int = 300

    # Disease.sh - no auth required
    DISEASE_SH_BASE: str = "https://disease.sh/v3"

    # WHO GHO OData - no auth required
    WHO_GHO_BASE: str = "https://ghoapi.azureedge.net/api"

    # CDC Open Data - no auth required
    CDC_API_BASE: str = "https://data.cdc.gov/resource"
    CDC_APP_TOKEN: Optional[str] = None

    # HealthMap - no auth required
    HEALTHMAP_BASE: str = "https://healthmap.org"

    # ProMED RSS - no auth required
    PROMED_RSS: str = "https://promedmail.org/feed/"

    # ECDC - no auth required
    ECDC_BASE: str = "https://opendata.ecdc.europa.eu"

    # CDC FluView RSS - no auth required
    CDC_FLUVIEW_RSS: str = "https://tools.cdc.gov/api/v2/resources/media/404952.rss"

    # ETL refresh interval in minutes
    ETL_REFRESH_MINUTES: int = 5
    DEBUG: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
