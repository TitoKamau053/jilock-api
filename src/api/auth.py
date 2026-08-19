import jwt
from jwt import PyJWKClient
from fastapi import Security, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from config.settings import settings

security = HTTPBearer()

# Automatically fetches and caches the public keys from your Supabase JWKS endpoint
jwks_client = PyJWKClient(settings.SUPABASE_JWKS_URL)


def verify_supabase_token(credentials: HTTPAuthorizationCredentials = Security(security)) -> str:
    token = credentials.credentials
    try:
        # Grab the correct public signing key for this specific token
        signing_key = jwks_client.get_signing_key_from_jwt(token)

        # Decode the token securely (Notice ES256 is explicitly allowed here)
        decoded_token = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256", "HS256", "ES256"],
            audience="authenticated"
        )

        uid = decoded_token.get('sub')
        if not uid:
            raise ValueError("Token does not contain a valid UID.")
        return uid

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authentication credentials: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )