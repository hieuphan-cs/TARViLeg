"""
Domain-specific exceptions for TARViLeg.
"""

class TARViLegException(Exception):
    """Base exception for all TARViLeg errors."""
    pass


class ConfigurationError(TARViLegException):
    """Raised when configuration files or environment variables are invalid."""
    pass


class DocumentLoadError(TARViLegException):
    """Raised when document loading or parsing fails."""
    pass


class IndexingError(TARViLegException):
    """Raised when index creation, building, or persistence fails."""
    pass


class IndexNotFoundError(IndexingError):
    """Raised when an index file does not exist on disk."""
    pass


class TemporalParsingError(TARViLegException):
    """Raised when temporal expression extraction fails."""
    pass


class RetrievalError(TARViLegException):
    """Raised when retrieval operations fail."""
    pass


class GenerationError(TARViLegException):
    """Raised when LLM text generation or API call fails."""
    pass


class AuthenticationError(GenerationError):
    """Raised when API keys are missing or invalid."""
    pass
