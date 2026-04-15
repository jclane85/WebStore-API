"""
Provider-agnostic OIDC JWT authentication.

Works with Auth0, Azure AD (Entra ID), Keycloak, or any OIDC-compliant IdP.
Swap providers by changing AUTH_ISSUER and AUTH_AUDIENCE in .env — no code changes.
"""

from typing import Annotated

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config import settings

security = HTTPBearer()

_jwks_cache: dict | None = None


async def _get_jwks() -> dict:
    """Fetch JWKS from the OIDC discovery endpoint (cached in memory)."""
    global _jwks_cache
    if _jwks_cache is not None:
        return _jwks_cache

    well_known = f"{settings.auth_issuer.rstrip('/')}/.well-known/openid-configuration"
    async with httpx.AsyncClient() as client:
        oidc_config = (await client.get(well_known)).json()
        jwks_uri = oidc_config["jwks_uri"]
        _jwks_cache = (await client.get(jwks_uri)).json()
    return _jwks_cache


def _find_rsa_key(jwks: dict, kid: str) -> dict | None:
    for key in jwks.get("keys", []):
        if key["kid"] == kid:
            return key
    return None


async def validate_token(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
) -> dict:
    """
    Validate the JWT bearer token against the OIDC provider.
    Returns the decoded token payload (claims).
    """
    token = credentials.credentials

    if not settings.auth_issuer:
        # Auth not configured — allow passthrough in development
        return {"sub": "dev-user", "email": "dev@localhost", "roles": ["admin"]}

    try:
        unverified_header = jwt.get_unverified_header(token)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token header")

    jwks = await _get_jwks()
    rsa_key = _find_rsa_key(jwks, unverified_header.get("kid", ""))
    if rsa_key is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Key not found")

    try:
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=settings.auth_algorithms,
            audience=settings.auth_audience,
            issuer=settings.auth_issuer,
        )
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token validation failed")

    return payload


# Dependency alias for cleaner route signatures
CurrentUser = Annotated[dict, Depends(validate_token)]
