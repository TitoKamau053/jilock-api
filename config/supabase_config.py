import httpx
from supabase import create_client, Client
from config.settings import settings

# Initializes with the Secret Key so the backend has Service Role (Admin) privileges
supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SECRET_KEY)

# 1. Extract the automatically generated URL and Headers from the default client
postgrest_url = supabase.postgrest.session.base_url
postgrest_headers = supabase.postgrest.session.headers

# 2. Rebuild the synchronous session with HTTP/1.1
# This prevents Cloudflare from killing the idle connection while Gemini processes the image
supabase.postgrest.session = httpx.Client(
    base_url=postgrest_url,
    headers=postgrest_headers,
    http2=False
)