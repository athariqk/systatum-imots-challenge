from functools import lru_cache
from typing import Any, Dict

from beanie import PydanticObjectId
from fastapi_pagination import Page, Params
from fastapi_pagination.ext.beanie import apaginate

from ..core.exceptions import DeleteException, NotFoundException
from ..core.logging import get_logger
from ..service.decorators import handle_db_connection
from ..models.product import Product

_logger = get_logger("product-service")


class ProductService:
    def __init__(self) -> None:
        pass

    @handle_db_connection
    async def get_paginated_products(self, params: Params) -> Page[Product]:
        """
        :return: The paginated collection of Products from the database
        :rtype: Page[Product]
        """

        return await apaginate(Product.all(), params)

    @handle_db_connection
    async def get_product(self, oid: PydanticObjectId) -> Product:
        """
        Gets a single Product by Object ID
        
        :return: A single Product from the database
        :rtype: Product
        """

        found = await Product.get(oid)
        if not found:
            raise NotFoundException(resource=Product.__name__, id=oid)
        return found

    @handle_db_connection
    async def create_product(self, fields: Dict[str, Any]) -> Product:
        """
        :return: The Product entity after insertion to the database
        :rtype: Product
        """

        created = await Product(fields=fields).insert()
        _logger.info(f"Product created successfully: {created.id}")
        return created

    @handle_db_connection
    async def update_product(
        self, oid: PydanticObjectId, updated_fields: Dict[str, Any]
    ) -> Product:
        """
        :return: The updated Product entity
        :rtype: Product
        """

        product = await Product.get(oid)
        if not product:
            raise NotFoundException(resource=Product.__name__, id=oid)

        # Save/overwrite only the changed fields
        product.fields = updated_fields
        product = await product.save_changes()

        _logger.info(f"Product updated successfully: {product.id}")
        return product

    @handle_db_connection
    async def delete_product(self, oid: PydanticObjectId) -> int:
        """
        :return: The number of deleted Product
        :rtype: int
        """

        product = await Product.get(oid)
        if not product:
            raise NotFoundException(resource=Product.__name__, id=oid)

        delete = await product.delete()
        if not delete:
            raise DeleteException(resource=Product.__name__, id=oid)

        _logger.info(f"Product deleted successfully: {oid}")
        return delete.deleted_count


@lru_cache
def get_product_service() -> ProductService:
    return ProductService()
