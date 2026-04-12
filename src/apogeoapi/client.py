"""
ApogeoAPI Python SDK — HTTP client.
Zero external dependencies; uses urllib from the standard library.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from .exceptions import ApogeoAPIError, ApogeoAPIAuthError, ApogeoAPIRateLimitError

BASE_URL = "https://api.apogeoapi.com/v1"
USER_AGENT = "apogeoapi-python/1.0.0"


class ApogeoAPIClient:
    """
    Client for the ApogeoAPI REST API.

    Usage::

        from apogeoapi import ApogeoAPIClient

        client = ApogeoAPIClient(api_key="your_key")
        country = client.get_country("US")
        print(country["name"]["common"])  # "United States"
    """

    def __init__(self, api_key: str, base_url: str = BASE_URL) -> None:
        if not api_key:
            raise ValueError("api_key is required. Get yours at https://apogeoapi.com")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    # ------------------------------------------------------------------
    # Internal HTTP helper
    # ------------------------------------------------------------------

    def _request(self, path: str, params: dict | None = None) -> Any:
        url = f"{self.base_url}/{path.lstrip('/')}"
        if params:
            filtered = {k: v for k, v in params.items() if v is not None}
            if filtered:
                url = f"{url}?{urllib.parse.urlencode(filtered)}"

        req = urllib.request.Request(
            url,
            headers={
                "X-API-Key": self.api_key,
                "Accept": "application/json",
                "User-Agent": USER_AGENT,
            },
        )

        try:
            with urllib.request.urlopen(req) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            body: dict = {}
            try:
                body = json.loads(exc.read().decode())
            except Exception:
                pass

            if exc.code in (401, 403):
                raise ApogeoAPIAuthError(
                    body.get("message", "Unauthorized — check your API key"),
                    status_code=exc.code,
                    response=body,
                ) from exc
            if exc.code == 429:
                raise ApogeoAPIRateLimitError(
                    body.get("message", "Rate limit exceeded — upgrade your plan at https://apogeoapi.com/pricing"),
                    status_code=exc.code,
                    response=body,
                ) from exc
            raise ApogeoAPIError(
                body.get("message", f"HTTP {exc.code}"),
                status_code=exc.code,
                response=body,
            ) from exc

    # ------------------------------------------------------------------
    # Countries
    # ------------------------------------------------------------------

    def list_countries(
        self,
        *,
        region: str | None = None,
        subregion: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        fields: str | None = None,
    ) -> list[dict]:
        """Return a list of countries, optionally filtered by region or subregion."""
        return self._request(
            "countries",
            {"region": region, "subregion": subregion, "limit": limit, "offset": offset, "fields": fields},
        )

    def get_country(self, code: str, *, fields: str | None = None) -> dict:
        """
        Get a single country by ISO 3166-1 alpha-2 or alpha-3 code.

        :param code: e.g. ``"US"`` or ``"USA"``.
        """
        return self._request(f"countries/{code}", {"fields": fields})

    def search_countries(self, query: str, *, limit: int | None = None) -> list[dict]:
        """Full-text search across country names, capitals, and alt names."""
        return self._request("countries/search", {"q": query, "limit": limit})

    # ------------------------------------------------------------------
    # States / Provinces
    # ------------------------------------------------------------------

    def get_states(self, country_code: str) -> list[dict]:
        """Return all states/provinces for a given country ISO2 code."""
        return self._request(f"countries/{country_code}/states")

    # ------------------------------------------------------------------
    # Cities
    # ------------------------------------------------------------------

    def get_cities(
        self,
        country_code: str,
        *,
        state: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[dict]:
        """Return cities for a given country, optionally filtered by state name."""
        return self._request(
            f"countries/{country_code}/cities",
            {"state": state, "limit": limit, "offset": offset},
        )

    # ------------------------------------------------------------------
    # IP Geolocation
    # ------------------------------------------------------------------

    def geolocate_ip(self, ip: str) -> dict:
        """
        Geolocate an IPv4 or IPv6 address.

        Returns country, region, city, coordinates, timezone, ISP, and ASN data.
        """
        return self._request(f"geolocate/{ip}")

    # ------------------------------------------------------------------
    # Exchange Rates
    # ------------------------------------------------------------------

    def get_currency_rate(self, currency_code: str) -> dict:
        """
        Get the exchange rate for a currency relative to USD.

        :param currency_code: ISO 4217 code, e.g. ``"EUR"``.
        """
        return self._request(f"exchange-rates/{currency_code.upper()}")

    def list_exchange_rates(self) -> list[dict]:
        """Return exchange rates for all supported currencies (161 total)."""
        return self._request("exchange-rates")

    # ------------------------------------------------------------------
    # Global Search
    # ------------------------------------------------------------------

    def global_search(self, query: str, *, limit: int | None = None) -> dict:
        """
        Search across countries, cities, and currencies in a single request.

        Returns ``{"countries": [...], "cities": [...], "currencies": [...]}``.
        """
        return self._request("search", {"q": query, "limit": limit})
