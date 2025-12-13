import pytest
from unittest.mock import MagicMock, patch
from beanie import PydanticObjectId

from src.service.product import ProductService
from src.models.product import Product
from src.core.exceptions import NotFoundException, DeleteException


class TestProductService:
    """Unit tests for ProductService."""

    @pytest.fixture
    def product_service(self):
        """Create a ProductService instance."""
        return ProductService()

    @pytest.mark.asyncio
    async def test_get_paginated_products_success(self, product_service, sample_product_data):
        """Test getting paginated products successfully."""
        # Mock Product.all() and pagination
        mock_query = MagicMock()
        with patch.object(Product, 'all', return_value=mock_query):
            with patch('src.service.product.apaginate') as mock_paginate:
                mock_page = MagicMock()
                mock_page.items = [Product(fields=sample_product_data)]
                mock_page.total = 1
                mock_paginate.return_value = mock_page
                
                from fastapi_pagination import Params
                params = Params(page=1, size=10)
                result = await product_service.get_paginated_products(params)
                
                assert result == mock_page
                mock_paginate.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_product_success(self, product_service, created_product):
        """Test retrieving a product by ID successfully."""
        result = await product_service.get_product(created_product.id)
        
        assert result.id == created_product.id
        assert result.fields == created_product.fields

    @pytest.mark.asyncio
    async def test_get_product_not_found(self, product_service, valid_object_id):
        """Test retrieving a non-existent product raises NotFoundException."""
        with pytest.raises(NotFoundException) as exc_info:
            await product_service.get_product(PydanticObjectId(valid_object_id))
        
        assert "not found" in str(exc_info.value.message)

    @pytest.mark.asyncio
    async def test_create_product_success(self, product_service, clean_db, sample_product_data):
        """Test creating a product successfully."""
        result = await product_service.create_product(sample_product_data)
        
        assert result.id is not None
        assert result.fields == sample_product_data
        
        # Verify it's in the database
        found = await Product.get(result.id)
        assert found is not None
        assert found.fields == sample_product_data

    @pytest.mark.asyncio
    async def test_create_product_with_empty_fields(self, product_service, clean_db):
        """Test creating a product with empty fields."""
        result = await product_service.create_product({})
        
        assert result.id is not None
        assert result.fields == {}

    @pytest.mark.asyncio
    async def test_update_product_partial_update(self, product_service, created_product):
        """Test that updating/overwriting a single field preserves other fields."""
        original_fields = created_product.fields.copy()
        
        # Update only the price field
        partial_update = {"price": 299.99}
        result = await product_service.update_product(created_product.id, partial_update)
        
        assert result.id == created_product.id
        # The price should be updated
        assert result.fields["price"] == 299.99
        # Other fields should be preserved
        assert result.fields["name"] == original_fields["name"]
        assert result.fields["description"] == original_fields["description"]
        assert result.fields["stock"] == original_fields["stock"]
        
        # Verify in database
        updated = await Product.get(created_product.id)
        assert updated is not None
        assert updated.fields["price"] == 299.99
        assert updated.fields["name"] == original_fields["name"]
        assert updated.fields["description"] == original_fields["description"]
        assert updated.fields["stock"] == original_fields["stock"]

    @pytest.mark.asyncio
    async def test_update_product_not_found(self, product_service, valid_object_id):
        """Test updating a non-existent product raises NotFoundException."""
        with pytest.raises(NotFoundException) as exc_info:
            await product_service.update_product(
                PydanticObjectId(valid_object_id),
                {"name": "Updated"}
            )
        
        assert "not found" in str(exc_info.value.message)

    @pytest.mark.asyncio
    async def test_delete_product_success(self, product_service, created_product):
        """Test deleting a product successfully."""
        result = await product_service.delete_product(created_product.id)
        
        assert result == 1
        
        # Verify it's deleted
        found = await Product.get(created_product.id)
        assert found is None

    @pytest.mark.asyncio
    async def test_delete_product_not_found(self, product_service, valid_object_id):
        """Test deleting a non-existent product raises NotFoundException."""
        with pytest.raises(NotFoundException) as exc_info:
            await product_service.delete_product(PydanticObjectId(valid_object_id))
        
        assert "not found" in str(exc_info.value.message)

    @pytest.mark.asyncio
    async def test_delete_product_fails_to_delete(self, product_service, created_product):
        """Test when delete operation returns None."""
        with patch.object(Product, 'delete', return_value=None):
            with pytest.raises(DeleteException) as exc_info:
                await product_service.delete_product(created_product.id)
            
            assert "Failed to delete" in str(exc_info.value.message)
