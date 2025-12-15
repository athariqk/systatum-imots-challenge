from contextlib import asynccontextmanager
from typing import Optional

from beanie import init_beanie
import certifi
from pymongo import AsyncMongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from ..models.product import Product

from .config import Settings
from .logging import get_logger

_logger = get_logger("database")

_client: Optional[AsyncMongoClient] = None


async def get_database_client(settings: Settings) -> AsyncMongoClient:
    """
    This gets the existing AsyncMongoClient instance if exists or creates a new one if it does not.
    """

    global _client

    if _client is None:
        try:
            _client = AsyncMongoClient(
                settings.database.uri,
                serverSelectionTimeoutMS=30000,
                connectTimeoutMS=20000,
                socketTimeoutMS=20000,
                tls=True,
                tlsCAFile=certifi.where(),
                tlsInsecure=settings.app.debug,
            )

            await _client.admin.command("ping")
            _logger.info("MongoDB client initialized successfully")

            await init_beanie(
                database=_client[settings.database.name], document_models=[Product]
            )

        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            _logger.error(f"Failed to connect to MongoDB: {e}")
            _client = None
            raise
        except Exception as e:
            _logger.error(f"Unexpected error initializing MongoDB client: {e}")
            _client = None
            raise

    return _client


async def close_database_client() -> None:
    global _client

    if _client is not None:
        await _client.close()
        _client = None
        _logger.info("MongoDB client closed")


@asynccontextmanager
async def get_database(settings: Settings):
    client = await get_database_client(settings)
    db = client[settings.database.name]

    try:
        yield db
    except Exception as e:
        _logger.error(f"Database operation error: {e}")
        raise
