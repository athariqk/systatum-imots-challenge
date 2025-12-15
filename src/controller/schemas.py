from typing import Any, Dict, Optional
from fastapi_pagination import Page
from pydantic import BaseModel
from beanie import PydanticObjectId


class ApiResponse(BaseModel):
    message: str
    status_code: int


class ResourceResponse(ApiResponse):
    data: Optional[Any]


class ResourcePaginatedResponse(ApiResponse):
    data: Page[Any]


class ProductCreate(BaseModel):
    fields: Dict[str, Any]


class ProductUpdate(ProductCreate):
    id: PydanticObjectId
