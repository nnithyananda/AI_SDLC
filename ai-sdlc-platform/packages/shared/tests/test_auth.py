import datetime as dt

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from ai_sdlc_shared.auth import Principal, decode_token, principal_from_claims


@pytest.fixture(scope="module")
def keypair():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return key, key.public_key()


def _make_token(private_key, **overrides):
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
    return jwt.encode(claims, private_key, algorithm="RS256")


def test_decode_and_map_claims(keypair):
    priv, pub = keypair
    token = _make_token(priv)
    claims = decode_token(
        token, signing_key=pub, audience="control-api", issuer="https://kc/realms/ai-sdlc"
    )
    principal = principal_from_claims(claims)
    assert isinstance(principal, Principal)
    assert principal.subject == "user-1"
    assert principal.username == "alice"
    assert "tm" in principal.roles
    assert principal.tenant == "tenant-a"


def test_wrong_audience_rejected(keypair):
    priv, pub = keypair
    token = _make_token(priv, aud="someone-else")
    with pytest.raises(jwt.InvalidAudienceError):
        decode_token(
            token, signing_key=pub, audience="control-api", issuer="https://kc/realms/ai-sdlc"
        )


def test_missing_tenant_claim_maps_to_none(keypair):
    priv, pub = keypair
    token = _make_token(priv, tenant=None)
    claims = decode_token(
        token, signing_key=pub, audience="control-api", issuer="https://kc/realms/ai-sdlc"
    )
    assert principal_from_claims(claims).tenant is None
