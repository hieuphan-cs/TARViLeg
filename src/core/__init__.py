"""
Core utilities, logging, exceptions, and configuration management.
"""

from src.core.config import AppSettings, settings
from src.core.exceptions import (
    AuthenticationError,
    ConfigurationError,
    DocumentLoadError,
    GenerationError,
    IndexingError,
    IndexNotFoundError,
    RetrievalError,
    TARViLegException,
    TemporalParsingError,
)
from src.core.logger import logger, setup_logger

__all__ = [
    "AppSettings",
    "settings",
    "logger",
    "setup_logger",
    "TARViLegException",
    "ConfigurationError",
    "DocumentLoadError",
    "IndexingError",
    "IndexNotFoundError",
    "TemporalParsingError",
    "RetrievalError",
    "GenerationError",
    "AuthenticationError",
]
