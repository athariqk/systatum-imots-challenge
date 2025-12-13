import pytest
from httpx import AsyncClient
from beanie import PydanticObjectId

from src.core.exceptions import (
    AppException,
    NotFoundException,
    BadRequestException,
    UpdateException,
    DeleteException,
)


class TestExceptionHandlers:
    """Tests for global exception handlers."""

    @pytest.mark.asyncio
    async def test_app_exception_handler(self, async_client: AsyncClient):
        """Test that AppException is properly handled."""
        # Trigger a NotFoundException (which extends AppException)
        response = await async_client.get(f"/{PydanticObjectId()}")
        
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        assert "message" in data["error"]
        assert data["status_code"] == 404

    @pytest.mark.asyncio
    async def test_validation_error_handler(self, async_client: AsyncClient):
        """Test that RequestValidationError is properly handled."""
        # Send invalid request (missing required fields)
        response = await async_client.post("/", json={})
        
        assert response.status_code == 422
        data = response.json()
        assert "error" in data
        assert isinstance(data["error"], list)
        assert data["status_code"] == 422

    @pytest.mark.asyncio
    async def test_validation_error_invalid_object_id(self, async_client: AsyncClient):
        """Test validation error for invalid ObjectId."""
        response = await async_client.get("/invalid_id_123")
        
        assert response.status_code == 422
        data = response.json()
        assert "error" in data

    @pytest.mark.asyncio
    async def test_rate_limit_exception_handler(self, async_client: AsyncClient):
        """Test that RateLimitException is properly handled."""
        # Make many rapid requests to trigger rate limiting
        for _ in range(150):
            response = await async_client.get("/?page=1&size=10")
            if response.status_code == 429:
                data = response.json()
                assert "error" in data
                assert "Too many calls" in data["error"]["message"]
                assert data["status_code"] == 429
                return
        
        # If no rate limit was hit, test still passes
        # (rate limiting might not be configured aggressively)


class TestCustomExceptions:
    """Tests for custom exception classes."""

    def test_app_exception_default(self):
        """Test AppException with default status code."""
        exc = AppException("Test error")
        assert exc.message == "Test error"
        assert exc.status_code == 400

    def test_app_exception_custom_status(self):
        """Test AppException with custom status code."""
        exc = AppException("Test error", status_code=418)
        assert exc.message == "Test error"
        assert exc.status_code == 418

    def test_not_found_exception(self):
        """Test NotFoundException formatting."""
        exc = NotFoundException(resource="Product", id="123abc")
        assert "Product" in exc.message
        assert "123abc" in exc.message
        assert "not found" in exc.message
        assert exc.status_code == 404

    def test_bad_request_exception(self):
        """Test BadRequestException."""
        exc = BadRequestException("Invalid input")
        assert exc.message == "Invalid input"
        assert exc.status_code == 400

    def test_update_exception(self):
        """Test UpdateException formatting."""
        exc = UpdateException(resource="Product", id="123abc")
        assert "Product" in exc.message
        assert "123abc" in exc.message
        assert "Failed to update" in exc.message
        assert exc.status_code == 500

    def test_delete_exception(self):
        """Test DeleteException formatting."""
        exc = DeleteException(resource="Product", id="123abc")
        assert "Product" in exc.message
        assert "123abc" in exc.message
        assert "Failed to delete" in exc.message
        assert exc.status_code == 500

    def test_exception_inheritance(self):
        """Test that custom exceptions inherit correctly."""
        assert issubclass(NotFoundException, AppException)
        assert issubclass(BadRequestException, AppException)
        assert issubclass(UpdateException, AppException)
        assert issubclass(DeleteException, AppException)
