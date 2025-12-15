import pytest
from httpx import AsyncClient
from unittest.mock import patch

from src.models.product import Product


class TestProductRoutes:
    """Integration tests for product API routes."""

    @pytest.mark.asyncio
    async def test_read_products_empty(self, async_client: AsyncClient, clean_db):
        """Test GET /products with empty database."""
        response = await async_client.get("/?page=1&size=10")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status_code"] == 200
        assert data["message"] == "success"
        assert data["data"]["items"] == []
        assert data["data"]["total"] == 0

    @pytest.mark.asyncio
    async def test_read_products_with_data(self, async_client: AsyncClient, created_product):
        """Test GET /products with data."""
        response = await async_client.get("/?page=1&size=10")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status_code"] == 200
        assert len(data["data"]["items"]) == 1
        assert data["data"]["items"][0]["fields"] == created_product.fields

    @pytest.mark.asyncio
    async def test_read_products_pagination(self, async_client: AsyncClient, clean_db):
        """Test pagination parameters."""
        # Create multiple products
        for i in range(15):
            await Product(fields={"name": f"Product {i}", "price": i * 10}).insert()
        
        # First page
        response = await async_client.get("/?page=1&size=10")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 10
        assert data["data"]["page"] == 1
        
        # Second page
        response = await async_client.get("/?page=2&size=10")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 5
        assert data["data"]["page"] == 2

    @pytest.mark.asyncio
    async def test_read_product_success(self, async_client: AsyncClient, created_product):
        """Test GET /products/{id} with valid ID."""
        response = await async_client.get(f"/{created_product.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status_code"] == 200
        assert data["data"]["fields"] == created_product.fields

    @pytest.mark.asyncio
    async def test_read_product_not_found(self, async_client: AsyncClient, valid_object_id):
        """Test GET /products/{id} with non-existent ID."""
        response = await async_client.get(f"/{valid_object_id}")
        
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["error"]["message"]

    @pytest.mark.asyncio
    async def test_read_product_invalid_id(self, async_client: AsyncClient, invalid_object_id):
        """Test GET /products/{id} with invalid ID format."""
        response = await async_client.get(f"/{invalid_object_id}")
        
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_create_product_success(self, async_client: AsyncClient, clean_db, sample_product_data):
        """Test POST /products with valid data."""
        response = await async_client.post("/", json={"fields": sample_product_data})
        
        assert response.status_code == 201
        data = response.json()
        assert data["status_code"] == 201
        assert data["data"]["fields"] == sample_product_data
        assert "_id" in data["data"]

    @pytest.mark.asyncio
    async def test_create_product_empty_fields(self, async_client: AsyncClient, clean_db):
        """Test POST /products with empty fields."""
        response = await async_client.post("/", json={"fields": {}})
        
        assert response.status_code == 201
        data = response.json()
        assert data["data"]["fields"] == {}

    @pytest.mark.asyncio
    async def test_create_product_missing_fields(self, async_client: AsyncClient, clean_db):
        """Test POST /products without fields property."""
        response = await async_client.post("/", json={})
        
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_update_product_success(self, async_client: AsyncClient, created_product):
        """Test PATCH /products with valid data performs partial update."""
        original_fields = created_product.fields.copy()
        new_fields = {"name": "Updated Product", "price": 299.99}
        response = await async_client.patch(
            "/",
            json={"id": str(created_product.id), "fields": new_fields}
        )
        
        assert response.status_code == 201
        data = response.json()
        # Verify updated fields
        assert data["data"]["fields"]["name"] == "Updated Product"
        assert data["data"]["fields"]["price"] == 299.99
        # Verify preserved fields
        assert data["data"]["fields"]["description"] == original_fields["description"]
        assert data["data"]["fields"]["stock"] == original_fields["stock"]

    @pytest.mark.asyncio
    async def test_update_product_not_found(self, async_client: AsyncClient, valid_object_id):
        """Test PATCH /products with non-existent ID."""
        response = await async_client.patch(
            "/",
            json={"id": valid_object_id, "fields": {"name": "Updated"}}
        )
        
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_product_invalid_id(self, async_client: AsyncClient, invalid_object_id):
        """Test PATCH /products with invalid ID format."""
        response = await async_client.patch(
            "/",
            json={"id": invalid_object_id, "fields": {"name": "Updated"}}
        )
        
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_delete_product_success(self, async_client: AsyncClient, created_product):
        """Test DELETE /products with valid ID."""
        response = await async_client.delete(f"/?id={created_product.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"] == 1
        
        # Verify it's deleted
        found = await Product.get(created_product.id)
        assert found is None

    @pytest.mark.asyncio
    async def test_delete_product_not_found(self, async_client: AsyncClient, valid_object_id):
        """Test DELETE /products with non-existent ID."""
        response = await async_client.delete(f"/?id={valid_object_id}")
        
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_product_invalid_id(self, async_client: AsyncClient, invalid_object_id):
        """Test DELETE /products with invalid ID format."""
        response = await async_client.delete(f"/?id={invalid_object_id}")
        
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_rate_limiting(self, async_client: AsyncClient, clean_db):
        """Test rate limiting on endpoints."""
        # This test depends on your rate limit configuration
        # Make multiple rapid requests to test rate limiting
        responses = []
        for _ in range(100):
            response = await async_client.get("/?page=1&size=10")
            responses.append(response.status_code)
        
        # At least some requests should succeed
        assert 200 in responses
        # Some might be rate limited (429) depending on configuration
        assert 429 in responses

    @pytest.mark.asyncio
    async def test_database_connection_failure(self, async_client: AsyncClient):
        """Test handling of database connection failures."""
        with patch('src.service.product.Product.all') as mock_all:
            mock_all.side_effect = Exception("Connection failed")
            
            response = await async_client.get("/?page=1&size=10")
            
            # Should return 500 or 503 depending on exception handling
            assert response.status_code in [500, 503]

    @pytest.mark.asyncio
    async def test_api_caching(self, async_client: AsyncClient):
        """Test GET /products returns cached response."""
        response = await async_client.get("/?page=1&size=10")
        assert response.headers["X-FastAPI-Cache"] == "MISS"
        
        response = await async_client.get("/?page=1&size=10")
        assert response.headers["X-FastAPI-Cache"] == "HIT"
        
        response = await async_client.get("/?page=2&size=10")
        assert response.headers["X-FastAPI-Cache"] == "MISS"
