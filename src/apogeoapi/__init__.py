"""
ApogeoAPI Python SDK — Official Python client for ApogeoAPI.
IP geolocation, countries, cities, states, and exchange rates.
"""

from .client import ApogeoAPIClient
from .exceptions import ApogeoAPIError, ApogeoAPIAuthError, ApogeoAPIRateLimitError

__version__ = "1.0.0"
__all__ = [
    "ApogeoAPIClient",
    "ApogeoAPIError",
    "ApogeoAPIAuthError",
    "ApogeoAPIRateLimitError",
]
