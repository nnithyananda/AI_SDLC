from collections.abc import AsyncIterator

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from temporalio.client import Client

from ai_sdlc_shared.auth import Principal, TokenVerifier
from ai_sdlc_shared.config import get_settings
from ai_sdlc_shared.db import get_sessionmaker

_verifier: TokenVerifier | None = None


def get_verifier() -> TokenVerifier:
    global _verifier
    if _verifier is None:
        _verifier = TokenVerifier()
    return _verifier


async def get_session() -> AsyncIterator[AsyncSession]:
    async with get_sessionmaker()() as session:
        yield session


def _bearer(request: Request) -> str:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="missing bearer token")
    return header[len("Bearer ") :]


async def get_principal(
    request: Request,
    verifier: TokenVerifier = Depends(get_verifier),  # noqa: B008
) -> Principal:
    token = _bearer(request)
    try:
        return verifier.verify(token)
    except Exception as exc:  # noqa: BLE001 - any verification failure is a 401
        raise HTTPException(  # noqa: B904
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid token"
        ) from exc


def require(*roles: str):
    """Dependency factory: require an allowed role AND tenant-claim == path tenant_id."""

    async def _dep(tenant_id: str, principal: Principal = Depends(get_principal)) -> Principal:  # noqa: B008
        if roles and not (principal.roles & set(roles)):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="role not permitted")
        if principal.tenant != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="cross-tenant access denied"
            )
        return principal

    return _dep


_temporal: Client | None = None


async def get_temporal_client() -> Client:
    global _temporal
    if _temporal is None:
        _temporal = await Client.connect(get_settings().temporal_target)
    return _temporal
