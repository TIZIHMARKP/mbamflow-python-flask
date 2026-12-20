
import os
from datetime import timedelta
from dotenv import load_dotenv


load_dotenv()

class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        hours = int(os.getenv("JWT_EXPIRES_HOURS", "24"))
    ) # for development, after development i would change it back to 10 minutes for money security sake
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    
    FX_API_URL = os.getenv("FX_API_URL")
    FX_API_KEY = os.getenv("FX_API_KEY")
    FX_CACHE_SECONDS = int(os.getenv("FX_CACHE_SECONDS", 300))
    WELCOME_BONUS_MINOR = int(os.getenv("WELCOME_BONUS_MINOR", 100000))

    SUPPORTED_CURRENCIES = ["USD", "EUR", "GBP", "XAF", "NGN", "INR",]

    CARD_ENCRYPTION_KEY = os.getenv("CARD_ENCRYPTION_KEY", "")

    FRONTEND_URLS = os.getenv("FRONTEND_URLS", "http://localhost:3000").split(",")

    if not SQLALCHEMY_DATABASE_URI:
        raise RuntimeError(
            "DATABASE_URL not set"
        )


class DevelopmentConfig(BaseConfig):
    DEBUG = True

class ProductionConfig(BaseConfig):
    DEBUG = False

config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}

