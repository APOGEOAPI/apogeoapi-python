"""Tests for ApogeoAPIClient — no network required."""
import json
import urllib.error
from unittest.mock import MagicMock, patch

import pytest

from apogeoapi import ApogeoAPIAuthError, ApogeoAPIClient, ApogeoAPIRateLimitError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _mock_response(data: dict):
    ctx = MagicMock()
    ctx.__enter__ = lambda s: s
    ctx.__exit__ = MagicMock(return_value=False)
    ctx.read.return_value = json.dumps(data).encode()
    return ctx


def _http_error(code: int, body: dict):
    err = urllib.error.HTTPError(url="", code=code, msg="", hdrs=MagicMock(), fp=None)
    err.read = lambda: json.dumps(body).encode()
    return err


# ---------------------------------------------------------------------------
# Happy-path
# ---------------------------------------------------------------------------

@patch("urllib.request.urlopen")
def test_get_country(mock_open):
    mock_open.return_value = _mock_response({"name": {"common": "United States"}})
    client = ApogeoAPIClient(api_key="test")
    result = client.get_country("US")
    assert result["name"]["common"] == "United States"


@patch("urllib.request.urlopen")
def test_geolocate_ip(mock_open):
    mock_open.return_value = _mock_response({"city": "Berlin", "country": {"iso2": "DE"}})
    client = ApogeoAPIClient(api_key="test")
    assert client.geolocate_ip("9.9.9.9")["city"] == "Berlin"


@patch("urllib.request.urlopen")
def test_get_currency_rate(mock_open):
    mock_open.return_value = _mock_response({"code": "EUR", "usdRate": 0.92})
    client = ApogeoAPIClient(api_key="test")
    assert client.get_currency_rate("eur")["usdRate"] == 0.92


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------

def test_empty_api_key_raises():
    with pytest.raises(ValueError, match="api_key is required"):
        ApogeoAPIClient(api_key="")


@patch("urllib.request.urlopen")
def test_401_raises_auth_error(mock_open):
    mock_open.side_effect = _http_error(401, {"message": "Unauthorized"})
    with pytest.raises(ApogeoAPIAuthError):
        ApogeoAPIClient(api_key="bad").get_country("US")


@patch("urllib.request.urlopen")
def test_429_raises_rate_limit_error(mock_open):
    mock_open.side_effect = _http_error(429, {"message": "Too many requests"})
    with pytest.raises(ApogeoAPIRateLimitError):
        ApogeoAPIClient(api_key="ok").list_countries()
