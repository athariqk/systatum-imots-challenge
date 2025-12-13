# Test Suite

**!!! AUTO GENERATED WITH LLM, MAY BE OUTDATED !!!**

## Test Structure

```
tests/
├── conftest.py                 # Test fixtures and configuration
├── test_product_service.py     # Unit tests for ProductService
├── test_api_routes.py          # Integration tests for API routes
├── test_exceptions.py          # Tests for exception handlers
└── test_decorators.py          # Tests for decorators
```

## Test Coverage

### 1. **conftest.py** - Test Configuration
- Event loop fixture for async tests
- Test settings with in-memory database
- Database client setup/teardown
- Clean database fixture
- Test data fixtures (sample products, valid/invalid IDs)

### 2. **test_product_service.py** - ProductService Unit Tests
- Get paginated products (success)
- Get single product (success/not found)
- Create product (success/empty fields)
- Update product (success/not found)
- Delete product (success/not found/deletion failure)

### 3. **test_api_routes.py** - API Integration Tests
- GET /products - empty, with data, pagination
- GET /products/{id} - success, not found, invalid ID
- POST /products - success, validation errors
- PATCH /products - success, not found, invalid ID
- DELETE /products - success, not found, invalid ID
- Rate limiting behavior
- Database connection failure handling

### 4. **test_exceptions.py** - Exception Handler Tests
- AppException handler (404, 500, etc.)
- RequestValidationError handler (422)
- RateLimitException handler (429)
- Custom exception formatting
- Exception inheritance chain

### 5. **test_decorators.py** - Decorator Tests
- handle_db_connection success cases
- ServerSelectionTimeoutError handling
- ConnectionFailure handling
- AppException pass-through
- Error logging verification
- Function metadata preservation

## Running Tests

### Install test dependencies:
```bash
uv pip install -e ".[test]"
```

### Run all tests:
```bash
pytest
```

### Run with coverage:
```bash
pytest --cov=src --cov-report=html
```

### Run specific test files:
```bash
pytest tests/test_product_service.py
pytest tests/test_api_routes.py -v
```

### Run by marker:
```bash
pytest -m unit          # Unit tests only
pytest -m integration   # Integration tests only
pytest -m "not slow"    # Skip slow tests
```

## Test Requirements

### Prerequisites:
- MongoDB instance running (for integration tests)
- Test database: `test_catalog`
- Python 3.13+

### Environment:
- Use `.env.example` as template
- Set `APP_DEBUG=true` for tests
- Configure `MONGODB_URI` to test database

## Coverage Goals
- Overall: 80%+ coverage
- Core services: 90%+ coverage
- API routes: 85%+ coverage
- Exception handlers: 100% coverage

## Notes
- All async tests use `pytest-asyncio`
- Database is cleaned before each test
- Mock external dependencies when needed
- Integration tests use real database connection
- Unit tests mock database calls where appropriate
