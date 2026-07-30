"""
Single shared Supabase client. Every model imports get_supabase() instead of
constructing its own client, so there's exactly one connection configuration
in the whole app.
"""

from supabase import create_client, Client
from config import Config

_client = None


def get_supabase() -> Client:
    global _client
    if _client is None:
        if not Config.SUPABASE_URL or not Config.SUPABASE_KEY:
            raise RuntimeError(
                "SUPABASE_URL and SUPABASE_KEY are not set. Copy .env.example to "
                ".env and fill in your Supabase project's URL and service_role key."
            )
        _client = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)
    return _client
