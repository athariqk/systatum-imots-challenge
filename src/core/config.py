from dataclasses import dataclass, field
from functools import lru_cache
from os import getenv

from dotenv import load_dotenv

load_dotenv()


APP_TITLE_KEY = "APP_TITLE"
APP_VERSION_KEY = "APP_VERSION"
APP_DEBUG_KEY = "APP_DEBUG"
ALLOWED_ORIGINS_KEY = "ALLOWED_ORIGINS"

LOG_LEVEL_KEY = "LOG_LEVEL"
MONGODB_URI_KEY = "MONGODB_URI"
MONGODB_DATABASE_NAME_KEY = "MONGODB_DATABASE_NAME"

API_CACHE_RESPONSE_KEY = "API_CACHE_RESPONSE"
API_CACHE_TIME_KEY = "API_CACHE_TIME"
RATE_LIMIT_ENABLED_KEY = "RATE_LIMIT_ENABLED"


@dataclass
class AppSettings:
    title: str = "Product Catalog Service (systatum challenge)"
    version: str = "0.1.0"
    debug: bool = False
    allowed_origins: list[str] = field(default_factory=lambda: ["http://localhost:3000", "http://localhost:8000"])
    
    def __post_init__(self):
        self.title = getenv(APP_TITLE_KEY, self.title)
        self.version = getenv(APP_VERSION_KEY, self.version)
        self.debug = getenv(APP_DEBUG_KEY, "false").lower() == "true"
        origins = getenv(ALLOWED_ORIGINS_KEY)
        if origins:
            self.allowed_origins = [origin.strip() for origin in origins.split(",")]


@dataclass
class LoggingSettings:
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    def __post_init__(self):
        self.level = getenv(LOG_LEVEL_KEY, self.level)


@dataclass
class DatabaseSettings:
    uri: str = "database-url"
    name: str = "database-name"
    
    def __post_init__(self):
        self.uri = getenv(MONGODB_URI_KEY, self.uri)
        self.name = getenv(MONGODB_DATABASE_NAME_KEY, self.name)


@dataclass
class Settings:
    app: AppSettings = field(default_factory=AppSettings)
    logging: LoggingSettings = field(default_factory=LoggingSettings)
    database: DatabaseSettings = field(default_factory=DatabaseSettings)
    
    api_cache_response: bool = False
    api_cache_time: int = 35000
    rate_limit_enabled: bool = True
    
    def __post_init__(self):
        self.api_cache_response = getenv(API_CACHE_RESPONSE_KEY, "false").lower() == "true"
        self.api_cache_time = int(getenv(API_CACHE_TIME_KEY, self.api_cache_time))
        self.rate_limit_enabled = getenv(RATE_LIMIT_ENABLED_KEY, "true").lower() == "true"


@lru_cache
def get_settings() -> Settings:
    return Settings()
