import httpx
from jose import jwt, jwk
from jose.backends import RSAKey

from app.core.config import settings


async def fetch_jwks() -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(settings.user_service_jwks_url)
        response.raise_for_status()
        return response.json()


def get_signing_key(jwks: dict, token: str) -> RSAKey | None:
    unverified = jwt.get_unverified_header(token)
    kid = unverified.get("kid")
    for key_data in jwks.get("keys", []):
        if key_data.get("kid") == kid:
            return jwk.construct(key_data)
    for key_data in jwks.get("keys", []):
        return jwk.construct(key_data)
    return None


async def verify_token(token: str) -> str | None:
    jwks = await fetch_jwks()
    key = get_signing_key(jwks, token)
    if not key:
        return None
    try:
        payload = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            options={"verify_aud": False, "verify_iss": False},
        )
        return payload.get("sub")
    except Exception:
        return None
