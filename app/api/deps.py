from fastapi import Depends, HTTPException, status, Header, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.db.db import get_supabase
from app.core.security import get_password_hash

security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Validates the Supabase JWT for PWA requests
    """
    supabase = get_supabase()
    token = credentials.credentials

    try:
        response = supabase.auth.get_user(token)

        if not response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Invalid authenticaion credentials',
                headers={'WWW-Authenticate': 'Bearer'},
            )
        return response.user
    
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Could not validate credentials',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    
async def get_current_device(
    x_relay_secret: str = Header(None, alias="X-Relay-Secret"),
    secret: str = Query(None)
):
    """
    Validates the custom secret for Extension requests
    """
    actual_secret = x_relay_secret or secret
    if not actual_secret:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Missing Device Secret',
        )
    
    supabase = get_supabase()
    incoming_hash = get_password_hash(actual_secret)

    response = supabase.table('devices').select('id, user_id').eq('secret_hash', incoming_hash).execute()

    if not response.data:
        raise HTTPException(status_code=401, detail='Invalid Device Secret')

    return response.data[0]