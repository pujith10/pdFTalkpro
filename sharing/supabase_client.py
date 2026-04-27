from __future__ import annotations

from functools import lru_cache

from core.settings import settings

try:
    from supabase import Client, create_client
except Exception:  # pragma: no cover
    Client = object
    create_client = None


@lru_cache(maxsize=1)
def get_supabase_client():
    if not settings.enable_supabase:
        return None
    if not settings.supabase_url or not settings.supabase_key or create_client is None:
        return None
    return create_client(settings.supabase_url, settings.supabase_key)
