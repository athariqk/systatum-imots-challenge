from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi_pagination import add_pagination
from ratelimit import RateLimitException
from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend

from .core import (
    AppException,
    close_database_client,
    get_database_client,
    get_settings,
    setup_logging,
    get_logger,
)
from .controller.routes import router

_logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    await get_database_client(settings)
    add_pagination(app)
    yield
    await close_database_client()


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app.title,
        version=settings.app.version,
        debug=settings.app.debug,
        lifespan=lifespan,
    )
    FastAPICache.init(
        InMemoryBackend(),
        prefix="api-cache",
        expire=settings.api_cache_time,
        enable=settings.api_cache_response,
    )

    setup_logging()
    _logger.info(
        f"API caching enabled: {FastAPICache.get_enable()}, expire time: {settings.api_cache_time} seconds"
    )
    _logger.info(
        f"Rate limit enabled: {settings.rate_limit_enabled}"
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.app.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Global exception handler
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"message": exc.message}, "status_code": exc.status_code},
        )

    @app.exception_handler(RequestValidationError)
    async def req_val_error_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "error": [{"message": error["msg"]} for error in exc.errors()],
                "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            },
        )

    @app.exception_handler(RateLimitException)
    async def ratelimit_handler(request: Request, exc: RateLimitException):
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "error": {"message": "Too many calls"},
                "status_code": status.HTTP_429_TOO_MANY_REQUESTS,
            },
        )

    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "version": settings.app.version}

    app.include_router(router)

    return app


app = create_app()
