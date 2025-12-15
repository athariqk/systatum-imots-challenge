from typing import Annotated
from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, status
from fastapi_pagination import Params
from fastapi_cache.decorator import cache

from .decorators import limits

from ..service.product import ProductService, get_product_service

from .schemas import (
    ProductCreate,
    ProductUpdate,
    ResourcePaginatedResponse,
    ResourceResponse,
)

router = APIRouter(tags=["Products"])


@router.get(
    "/",
    summary="Get All Products",
    description="Retrieve a paginated list of all products in the catalog. Supports pagination via query parameters.",
    response_model=ResourcePaginatedResponse,
    response_description="Paginated list of products retrieved successfully",
    status_code=status.HTTP_200_OK,
    operation_id="getAllProducts",
    responses={
        200: {"description": "Successful response with paginated products"},
        429: {"description": "Too many requests - rate limit exceeded"},
        500: {"description": "Internal server error"},
    },
)
@limits()
@cache()
async def read_products(
    params: Annotated[Params, Depends()],
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ResourcePaginatedResponse:
    page = await service.get_paginated_products(params)
    return ResourcePaginatedResponse(
        message="success", status_code=status.HTTP_200_OK, data=page
    )


@router.get(
    "/{id}",
    summary="Get Single Product",
    description="Retrieve a specific product by its MongoDB ObjectId (24 character hexadecimal string).",
    response_model=ResourceResponse,
    response_description="Product retrieved successfully",
    status_code=status.HTTP_200_OK,
    operation_id="getProductById",
    responses={
        200: {"description": "Product found and returned"},
        404: {"description": "Product not found"},
        422: {"description": "Invalid ObjectId format"},
        429: {"description": "Too many requests - rate limit exceeded"},
    },
)
@limits()
@cache()
async def read_product(
    id: PydanticObjectId,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ResourceResponse:
    product = await service.get_product(id)
    return ResourceResponse(
        message="success", status_code=status.HTTP_200_OK, data=product
    )


@router.post(
    "/",
    summary="Create Product",
    description="Create a new product in the catalog. The `fields` object accepts any JSON structure for flexible product data modeling.",
    response_model=ResourceResponse,
    response_description="Product created successfully",
    status_code=status.HTTP_201_CREATED,
    operation_id="createProduct",
    responses={
        201: {"description": "Product created successfully"},
        422: {"description": "Validation error - invalid request body"},
        429: {"description": "Too many requests - rate limit exceeded"},
        500: {"description": "Internal server error"},
    },
)
@limits()
async def create_product(
    product_create: ProductCreate,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ResourceResponse:
    created = await service.create_product(product_create.fields)
    return ResourceResponse(
        message="success", status_code=status.HTTP_201_CREATED, data=created
    )


@router.patch(
    "/",
    summary="Update Product (Partial)",
    description="Update an existing product with partial data. Only the fields provided will be updated, other fields remain unchanged. New fields are merged with existing ones.",
    response_model=ResourceResponse,
    response_description="Product updated successfully",
    status_code=status.HTTP_201_CREATED,
    operation_id="updateProduct",
    responses={
        201: {"description": "Product updated successfully"},
        404: {"description": "Product not found"},
        422: {"description": "Validation error - invalid request body or ObjectId"},
        429: {"description": "Too many requests - rate limit exceeded"},
        500: {"description": "Internal server error"},
    },
)
@limits()
async def update_product(
    product_update: ProductUpdate,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> ResourceResponse:
    updated = await service.update_product(product_update.id, product_update.fields)
    return ResourceResponse(
        message="success", status_code=status.HTTP_201_CREATED, data=updated
    )


@router.delete(
    "/",
    summary="Delete Product",
    description="Permanently delete a product from the catalog by its ObjectId. This action is **irreversible**.",
    response_model=ResourceResponse,
    response_description="Product deleted successfully",
    status_code=status.HTTP_200_OK,
    operation_id="deleteProduct",
    responses={
        200: {"description": "Product deleted successfully"},
        404: {"description": "Product not found"},
        422: {"description": "Invalid ObjectId format"},
        429: {"description": "Too many requests - rate limit exceeded"},
        500: {"description": "Failed to delete product"},
    },
)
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
