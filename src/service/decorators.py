from functools import wraps
from typing import Callable, Any, Optional
from pymongo.errors import ServerSelectionTimeoutError, ConnectionFailure

from ..core.exceptions import AppException
from ..core.logging import get_logger

_logger = get_logger("decorators")


def handle_db_connection(
    func: Optional[Callable] = None, *, wrap_unknown: bool = True
) -> Callable:
    """
    :param bool wrap_unknown: controls whether non-AppException errors are propagated (False)
    or wrapped into a generic 500 AppException (True).
    """

    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return await fn(*args, **kwargs)
            except (ServerSelectionTimeoutError, ConnectionFailure) as e:
                _logger.error(f"Database connection failed in {fn.__name__}: {e}")
                raise AppException(
                    message="Database connection failed. Please try again later.",
                    status_code=503,
                )
            except Exception as e:
                if isinstance(e, AppException):
                    raise
                _logger.error(f"Unexpected error in {fn.__name__}: {e}", exc_info=True)
                if wrap_unknown:
                    raise AppException(
                        message="Internal server error. Please try again later.",
                        status_code=500,
                    )
                raise

        return wrapper

    if func is None:
        return decorator
    return decorator(func)
