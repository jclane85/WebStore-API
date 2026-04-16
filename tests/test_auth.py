"""Tests for the auth dependencies module."""

import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from fastapi import HTTPException

from app.auth.dependencies import validate_token, _find_rsa_key


def test_find_rsa_key_returns_matching_key():
    jwks = {
        "keys": [
            {"kid": "key-1", "kty": "RSA", "n": "abc"},
            {"kid": "key-2", "kty": "RSA", "n": "def"},
        ]
    }
    result = _find_rsa_key(jwks, "key-2")
    assert result is not None
    assert result["kid"] == "key-2"
    assert result["n"] == "def"


def test_find_rsa_key_returns_none_for_missing_kid():
    jwks = {
        "keys": [
            {"kid": "key-1", "kty": "RSA", "n": "abc"},
        ]
    }
    result = _find_rsa_key(jwks, "nonexistent")
    assert result is None


def test_find_rsa_key_handles_empty_keys():
    jwks = {"keys": []}
    result = _find_rsa_key(jwks, "any-kid")
    assert result is None


def test_find_rsa_key_handles_missing_keys_field():
    jwks = {}
    result = _find_rsa_key(jwks, "any-kid")
    assert result is None


@pytest.mark.asyncio
async def test_validate_token_dev_passthrough():
    """When auth_issuer is empty, validate_token returns a dev user."""
    mock_credentials = MagicMock()
    mock_credentials.credentials = "any-token"

    with patch("app.auth.dependencies.settings") as mock_settings:
        mock_settings.auth_issuer = ""
        result = await validate_token(mock_credentials)

    assert result["sub"] == "dev-user"
    assert result["email"] == "dev@localhost"
    assert "admin" in result["roles"]


@pytest.mark.asyncio
async def test_validate_token_invalid_header():
    """An invalid JWT header should raise 401."""
    mock_credentials = MagicMock()
    mock_credentials.credentials = "not-a-jwt"

    with patch("app.auth.dependencies.settings") as mock_settings:
        mock_settings.auth_issuer = "https://example.com/"
        with pytest.raises(HTTPException) as exc_info:
            await validate_token(mock_credentials)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid token header"


@pytest.mark.asyncio
async def test_validate_token_key_not_found():
    """A JWT with an unknown kid should raise 401."""
    import base64, json

    header = base64.urlsafe_b64encode(
        json.dumps({"alg": "RS256", "typ": "JWT", "kid": "unknown-kid"}).encode()
    ).rstrip(b"=").decode()
    payload = base64.urlsafe_b64encode(
        json.dumps({"sub": "1234567890"}).encode()
    ).rstrip(b"=").decode()
    fake_sig = base64.urlsafe_b64encode(b"fakesig").rstrip(b"=").decode()
    token = f"{header}.{payload}.{fake_sig}"

    mock_credentials = MagicMock()
    mock_credentials.credentials = token

    fake_jwks = {"keys": [{"kid": "other-kid", "kty": "RSA"}]}

    with patch("app.auth.dependencies.settings") as mock_settings:
        mock_settings.auth_issuer = "https://example.com/"
        with patch("app.auth.dependencies._get_jwks", new_callable=AsyncMock, return_value=fake_jwks):
            with pytest.raises(HTTPException) as exc_info:
                await validate_token(mock_credentials)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Key not found"
