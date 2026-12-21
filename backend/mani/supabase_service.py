# ABOUTME: Reaches Supabase's own HTTP APIs (Auth Admin, Storage) as the service role, over one shared client.
# ABOUTME: Gives callers the client, the project's base URL and the service-role headers; main.py closes it at shutdown.

from __future__ import annotations

import httpx

from mani.config import get_settings

_client: httpx.AsyncClient | None = None


def http() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(timeout=10.0)
    return _client


async def close() -> None:
    global _client
    if _client is not None:
        await _client.aclose()
        _client = None


def base_url() -> str:
    return get_settings().supabase_url.rstrip("/")


def headers() -> dict[str, str]:
    key = get_settings().supabase_service_role_key
    return {"Authorization": f"Bearer {key}", "apikey": key}
