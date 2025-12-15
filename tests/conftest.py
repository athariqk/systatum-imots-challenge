import pytest
import pytest_asyncio
from typing import AsyncGenerator, Any, cast
from beanie import PydanticObjectId, init_beanie
from mongomock_motor import AsyncMongoMockClient
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport
from ratelimit.decorators import RateLimitDecorator

from src.main import create_app
from src.models.product import Product
from src.core.config import Settings, DatabaseSettings, AppSettings


@pytest.fixture(autouse=True)
def reset_rate_limits():
    """Reset rate limit counters before each test to avoid cross-test bleed."""
    from src.controller import routes

    for func in (
        routes.read_products,
        routes.read_product,
        routes.create_product,
        routes.update_product,
        routes.delete_product,
    ):
        if not func.__closure__:
            continue
        for cell in func.__closure__:
            limiter = cell.cell_contents
            if isinstance(limiter, RateLimitDecorator):
                limiter.num_calls = 0 # type: ignore
                limiter.last_reset = limiter.clock() # type: ignore


@pytest.fixture(autouse=True)
async def clear_cache():
    """Clear FastAPI cache before each test to prevent cross-test contamination."""
    from fastapi_cache import FastAPICache
    
    # Clear cache before test
    await FastAPICache.clear()
    
    yield
    
    # Clear cache after test
    await FastAPICache.clear()


@pytest_asyncio.fixture(scope="function")
async def test_settings() -> Settings:
    """Create test settings with mock MongoDB."""
    settings = Settings()
    settings.database = DatabaseSettings(
        uri="mongodb://localhost:27017", name="test_catalog"
    )
    settings.app = AppSettings(debug=True)
    return settings


@pytest_asyncio.fixture(scope="function")
async def test_db_client(test_settings: Settings) -> AsyncGenerator:
    """Create a mock database client per test function."""
    # Use async mongomock client so awaited collection methods work
    client = AsyncMongoMockClient()
    db = cast(Any, client[test_settings.database.name])

    # Beanie calls database.command({"buildInfo": 1}) during init; mongomock does not implement it.
    async def mock_command(*args, **kwargs):
        # Return a realistic buildInfo response so Beanie can parse the Mongo version
        return {"ok": 1, "version": "4.4.0"}

    db.command = mock_command  # type: ignore[attr-defined]

    # Initialize Beanie with mock database
    await init_beanie(database=db, document_models=[Product])

    yield client

    # Cleanup
    await client.drop_database(test_settings.database.name)


@pytest_asyncio.fixture
async def clean_db(test_db_client):
    """Clean database before each test."""
    await Product.delete_all()
    yield
    await Product.delete_all()


@pytest.fixture
def test_client() -> TestClient:
    """Create a test client for the FastAPI app."""
    app = create_app()
    return TestClient(app)


@pytest_asyncio.fixture
async def async_client(test_db_client) -> AsyncGenerator:
    """Create an async test client with initialized database."""
    app = create_app()
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client


@pytest.fixture
def sample_product_data():
    """Sample product data for testing."""
    return {
        "name": "Test Product",
        "price": 99.99,
        "description": "A test product",
        "stock": 10
    }


@pytest_asyncio.fixture
async def created_product(clean_db, sample_product_data) -> Product:
    """Create a product in the database for testing."""
    product = Product(fields=sample_product_data)
    await product.insert()
    return product


@pytest.fixture
def valid_object_id() -> str:
    """Generate a valid MongoDB ObjectId string."""
    return str(PydanticObjectId())


@pytest.fixture
def invalid_object_id() -> str:
    """Invalid ObjectId for testing validation."""
    return "invalid_id_123"
