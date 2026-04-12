class ApogeoAPIError(Exception):
    """Base exception for ApogeoAPI errors."""

    def __init__(self, message: str, status_code: int | None = None, response: dict | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class ApogeoAPIAuthError(ApogeoAPIError):
    """Raised when the API key is missing or invalid (401/403)."""


class ApogeoAPIRateLimitError(ApogeoAPIError):
    """Raised when rate limit is exceeded (429)."""
