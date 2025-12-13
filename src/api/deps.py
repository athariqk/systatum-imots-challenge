from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from ..core import Settings, get_settings, get_database_client


async def get_db(settings: Annotated[Settings, Depends(get_settings)]) -> AsyncDatabase:
    """
    For direct database access (without ODM)
    """
    client = await get_database_client(settings)
    return client[settings.database.name]
