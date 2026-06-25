import datetime as dt

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import ASGITransport, AsyncClient

from ai_sdlc_shared.auth import Principal, decode_token, principal_from_claims


@pytest.fixture(scope="session")
def keypair():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return key, key.public_key()


@pytest.fixture
def make_token(keypair):
    priv, _ = keypair

    def _make(**overrides):
        now = dt.datetime.now(tz=dt.UTC)
        claims = {
            "sub": "user-1",
            "preferred_username": "alice",
            "iss": "https://kc/realms/ai-sdlc",
            "aud": "control-api",
            "iat": now,
            "exp": now + dt.timedelta(hours=1),
            "realm_access": {"roles": ["tm"]},
            "tenant": "tenant-a",
        }
        claims.update(overrides)
        claims = {k: v for k, v in claims.items() if v is not None}
        return jwt.encode(claims, priv, algorithm="RS256")

    return _make


class _LocalVerifier:
    """Test verifier: decodes with the local public key (no JWKS network)."""

    def __init__(self, public_key):
        self._pub = public_key

    def verify(self, token: str) -> Principal:
        claims = decode_token(
            token, signing_key=self._pub, audience="control-api", issuer="https://kc/realms/ai-sdlc"
        )
        return principal_from_claims(claims)


@pytest.fixture
def app(keypair):
    from control_api.app import create_app
    from control_api.deps import get_verifier

    _, pub = keypair
    application = create_app()
    application.dependency_overrides[get_verifier] = lambda: _LocalVerifier(pub)
    return application


@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
