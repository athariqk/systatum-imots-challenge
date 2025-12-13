from typing import Annotated
from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, status
from fastapi_pagination import Params
from ratelimit import limits

from ..service.product import ProductService, get_product_service

from .schemas import (
    ProductCreate,
    ProductUpdate,
    ResourcePaginatedResponse,
    ResourceResponse,
)

router = APIRouter(tags=["Products"])


@router.get(
    "/", response_model=ResourcePaginatedResponse, status_code=status.HTTP_200_OK
)
@limits()
async def read_products(
    params: Annotated[Params, Depends()],
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ResourcePaginatedResponse:
    page = await service.get_paginated_products(params)
    return ResourcePaginatedResponse(
        message="success", status_code=status.HTTP_200_OK, data=page
    )


@router.get("/{id}", response_model=ResourceResponse, status_code=status.HTTP_200_OK)
@limits()
async def read_product(
    id: PydanticObjectId,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ResourceResponse:
    product = await service.get_product(id)
    return ResourceResponse(
        message="success", status_code=status.HTTP_200_OK, data=product
    )


@router.post("/", response_model=ResourceResponse, status_code=status.HTTP_201_CREATED)
@limits()
async def create_product(
    product_create: ProductCreate,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ResourceResponse:
    created = await service.create_product(product_create.fields)
    return ResourceResponse(
        message="success", status_code=status.HTTP_201_CREATED, data=created
    )


@router.patch("/", response_model=ResourceResponse, status_code=status.HTTP_201_CREATED)
@limits()
async def update_product(
    product_update: ProductUpdate,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ResourceResponse:
    updated = await service.update_product(product_update.id, product_update.fields)
    return ResourceResponse(
        message="success", status_code=status.HTTP_201_CREATED, data=updated
    )


@router.delete("/", response_model=ResourceResponse, status_code=status.HTTP_200_OK)
@limits()
async def delete_product(
    id: PydanticObjectId,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ResourceResponse:
    count = await service.delete_product(id)
    return ResourceResponse(
        message="success",
        status_code=status.HTTP_200_OK,
        data=count,
    )
