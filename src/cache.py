import valkey.asyncio as valkey

from src.config import settings


def create_valkey_client(url: str) -> valkey.Valkey:
    """A TLS URL (`rediss://`, `valkeys://`, as Upstash issues) gets a verified TLS connection."""
    return valkey.from_url(url, decode_responses=True)


valkey_client = create_valkey_client(settings.VALKEY_URL)
