# config/__init__.py
from .settings import settings
from .supabase_config import supabase

# Expose them so other files can just write: from config import db, settings
__all__ = ["settings", "supabase"]