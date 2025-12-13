import logging
import sys

from .config import get_settings


def setup_logging() -> None:
    settings = get_settings()
    
    logging.basicConfig(
        level=settings.logging.level,
        format=settings.logging.format,
        handlers=[logging.StreamHandler(sys.stdout)]
    )
    
    # Suppress noisy loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
