from dataclasses import dataclass
from typing import Any

import jwt
from jwt import PyJWKClient

from .config import get_settings


@dataclass(frozen=True)
class Principal:
    subject: str
    username: str
    roles: frozenset[str]
    tenant: str | None


def principal_from_claims(claims: dict[str, Any]) -> Principal:
    roles = claims.get("realm_access", {}).get("roles", [])
    return Principal(
        subject=claims["sub"],
        username=claims.get("preferred_username", ""),
        roles=frozenset(roles),
        tenant=claims.get("tenant"),
    )


def decode_token(token: str, *, signing_key: Any, audience: str, issuer: str) -> dict[str, Any]:
    return jwt.decode(
        token,
        signing_key,
        algorithms=["RS256"],
        audience=audience,
        issuer=issuer,
        options={"require": ["exp", "iat", "sub"]},
    )


class TokenVerifier:
    """Verifies Keycloak RS256 tokens against the realm JWKS."""

    def __init__(
        self,
        jwks_url: str | None = None,
        audience: str | None = None,
        issuer: str | None = None,
    ) -> None:
        s = get_settings()
        self.audience = audience or s.oidc_audience
        self.issuer = issuer or s.oidc_issuer
        self._jwk_client = PyJWKClient(jwks_url or s.oidc_jwks_url)

    def verify(self, token: str) -> Principal:
        signing_key = self._jwk_client.get_signing_key_from_jwt(token).key
        claims = decode_token(
            token, signing_key=signing_key, audience=self.audience, issuer=self.issuer
        )
        return principal_from_claims(claims)
