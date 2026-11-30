import pytest
import valkey.asyncio as valkey

from src.cache import create_valkey_client


@pytest.mark.parametrize("scheme", ["rediss", "valkeys"])
def test_tls_valkey_url_uses_verified_ssl(scheme):
    client = create_valkey_client(f"{scheme}://default:pw@eu1-example.upstash.io:6379")
    pool = client.connection_pool
    assert pool.connection_class is valkey.SSLConnection
    # Upstash serves a publicly trusted certificate, so it must be verified.
    assert pool.connection_kwargs.get("ssl_cert_reqs", "required") == "required"


def test_plain_valkey_url_stays_plain():
    client = create_valkey_client("valkey://localhost:6379")
    assert client.connection_pool.connection_class is valkey.Connection
