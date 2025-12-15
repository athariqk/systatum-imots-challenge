from dataclasses import dataclass, field
from functools import lru_cache
from os import getenv

from dotenv import load_dotenv

load_dotenv()


@dataclass
class AppSettings:
    title: str = "Product Catalog Service (systatum challenge)"
    version: str = "0.1.0"
    debug: bool = False
    allowed_origins: list[str] = field(default_factory=lambda: ["http://localhost:3000", "http://localhost:8000"])
    
    def __post_init__(self):
        self.title = getenv("APP_TITLE", self.title)
        self.version = getenv("APP_VERSION", self.version)
        self.debug = getenv("APP_DEBUG", "false").lower() == "true"
        origins = getenv("ALLOWED_ORIGINS")
        if origins:
            self.allowed_origins = [origin.strip() for origin in origins.split(",")]


@dataclass
class LoggingSettings:
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    def __post_init__(self):
        self.level = getenv("LOG_LEVEL", self.level)


@dataclass
class DatabaseSettings:
    uri: str = "database-url"
    name: str = "database-name"
    
    def __post_init__(self):
        self.uri = getenv("MONGODB_URI", self.uri)
        self.name = getenv("MONGODB_DATABASE_NAME", self.name)


@dataclass
class Settings:
    app: AppSettings = field(default_factory=AppSettings)
    logging: LoggingSettings = field(default_factory=LoggingSettings)
    database: DatabaseSettings = field(default_factory=DatabaseSettings)
    
    api_cache_response: bool = False
    api_cache_expire: int = 35000
    
    def __post_init__(self):
        self.api_cache_response = getenv("API_CACHE_RESPONSE", "false").lower() == "true"
        self.api_cache_expire = int(getenv("API_CACHE_EXPIRE", self.api_cache_expire))


@lru_cache
def get_settings() -> Settings:
    return Settings()
