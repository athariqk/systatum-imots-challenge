import pytest
from unittest.mock import patch
from pymongo.errors import ServerSelectionTimeoutError, ConnectionFailure

from src.service.decorators import handle_db_connection
from src.core.exceptions import AppException


class TestHandleDbConnectionDecorator:
    """Tests for the handle_db_connection decorator."""

    @pytest.mark.asyncio
    async def test_decorator_success(self):
        """Test that decorator passes through successful function calls."""
        @handle_db_connection(wrap_unknown=False)
        async def successful_function():
            return "success"
        
        result = await successful_function()
        assert result == "success"

    @pytest.mark.asyncio
    async def test_decorator_with_args_kwargs(self):
        """Test that decorator preserves function arguments."""
        @handle_db_connection(wrap_unknown=False)
        async def function_with_args(a, b, c=None):
            return f"{a}-{b}-{c}"
        
        result = await function_with_args("x", "y", c="z")
        assert result == "x-y-z"

    @pytest.mark.asyncio
    async def test_decorator_catches_server_selection_timeout(self):
        """Test that decorator catches ServerSelectionTimeoutError."""
        @handle_db_connection(wrap_unknown=False)
        async def failing_function():
            raise ServerSelectionTimeoutError("Connection timeout")
        
        with pytest.raises(AppException) as exc_info:
            await failing_function()
        
        assert exc_info.value.status_code == 503
        assert "Database connection failed" in exc_info.value.message

    @pytest.mark.asyncio
    async def test_decorator_catches_connection_failure(self):
        """Test that decorator catches ConnectionFailure."""
        @handle_db_connection(wrap_unknown=False)
        async def failing_function():
            raise ConnectionFailure("Connection failed")
        
        with pytest.raises(AppException) as exc_info:
            await failing_function()
        
        assert exc_info.value.status_code == 503
        assert "Database connection failed" in exc_info.value.message

    @pytest.mark.asyncio
    async def test_decorator_preserves_app_exceptions(self):
        """Test that decorator doesn't wrap AppException."""
        @handle_db_connection(wrap_unknown=False)
        async def function_with_app_exception():
            raise AppException("Custom error", status_code=400)
        
        with pytest.raises(AppException) as exc_info:
            await function_with_app_exception()
        
        assert exc_info.value.message == "Custom error"
        assert exc_info.value.status_code == 400

    @pytest.mark.asyncio
    async def test_decorator_logs_connection_errors(self):
        """Test that decorator logs connection errors."""
        @handle_db_connection(wrap_unknown=False)
        async def failing_function():
            raise ServerSelectionTimeoutError("Connection timeout")
        
        with patch('src.service.decorators._logger') as mock_logger:
            with pytest.raises(AppException):
                await failing_function()
            
            mock_logger.error.assert_called_once()
            call_args = mock_logger.error.call_args[0][0]
            assert "Database connection failed" in call_args

    @pytest.mark.asyncio
    async def test_decorator_logs_unexpected_errors(self):
        """Test that decorator logs unexpected errors with traceback."""
        @handle_db_connection(wrap_unknown=False)
        async def function_with_generic_error():
            raise ValueError("Unexpected error")
        
        with patch('src.service.decorators._logger') as mock_logger:
            with pytest.raises(ValueError):
                await function_with_generic_error()
            
            mock_logger.error.assert_called_once()
            call_args = mock_logger.error.call_args
            assert "Unexpected error" in call_args[0][0]
            # Verify exc_info=True was used for traceback
            assert call_args[1].get('exc_info') is True

    @pytest.mark.asyncio
    async def test_decorator_reraises_unknown_exceptions(self):
        """Test that decorator re-raises non-AppException errors."""
        @handle_db_connection(wrap_unknown=False)
        async def function_with_value_error():
            raise ValueError("Some error")
        
        with pytest.raises(ValueError) as exc_info:
            await function_with_value_error()
        
        assert str(exc_info.value) == "Some error"

    @pytest.mark.asyncio
    async def test_decorator_preserves_function_metadata(self):
        """Test that decorator preserves function name and docstring."""
        @handle_db_connection(wrap_unknown=False)
        async def documented_function():
            """This is a docstring."""
            pass
        
        assert documented_function.__name__ == "documented_function"
        assert documented_function.__doc__ == "This is a docstring."

    @pytest.mark.asyncio
    async def test_decorator_with_return_value(self):
        """Test that decorator properly returns function results."""
        @handle_db_connection(wrap_unknown=False)
        async def function_returning_dict():
            return {"key": "value", "count": 42}
        
        result = await function_returning_dict()
        assert result == {"key": "value", "count": 42}

    @pytest.mark.asyncio
    async def test_decorator_with_none_return(self):
        """Test that decorator handles None return values."""
        @handle_db_connection(wrap_unknown=False)
        async def function_returning_none():
            return None
        
        result = await function_returning_none()
        assert result is None
