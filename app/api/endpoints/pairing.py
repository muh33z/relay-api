from fastapi import APIRouter, Depends, HTTPException, status
from app.api import deps
from app.core import security
from app.db.db import get_supabase
from app.schemas.pairing import PairingCodeResponse, PairingClaimRequest, PairingClaimResponse
from datetime import datetime, timedelta, timezone

router = APIRouter()

@router.post('/generate', response_model=PairingCodeResponse)
async def generate_code(user = Depends(deps.get_current_user)):
    """
    PWA calls this to get a code to show the user
    """
    supabase = get_supabase()
    raw_code = security.generate_pairing_code()

    code_hash = security.get_password_hash(raw_code)

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)

    data = {
        'code': code_hash,
        'user_id': user.id,
        'expires_at': expires_at.isoformat(),
        'claimed': False
    }

    supabase.table('pairing_codes').insert(data).execute()

    return {'code': raw_code}

@router.post('/claim', response_model=PairingClaimResponse)
async def claim_code(payload: PairingClaimRequest):
    """
    Extension calls this with the raw code
    """
    supabase = get_supabase()
    submitted_hash = security.get_password_hash(payload.code)

    result = supabase.table('pairing_codes') \
        .select('*') \
        .eq('code', submitted_hash) \
        .eq('claimed', False) \
        .gt('expires_at', datetime.now(timezone.utc).isoformat()) \
        .execute()
    
    if not result.data:
        raise HTTPException(status_code=400, detail='Invalid or expired pairing code')
    
    pairing_data = result.data[0]
    user_id = pairing_data['user_id']

    # Fetch the profile separately since pairing_codes links to auth.users, not profiles
    profile_result = supabase.table('profiles').select('username, id').eq('id', user_id).execute()
    if not profile_result.data:
        raise HTTPException(status_code=404, detail='Profile not found')
    profile = profile_result.data[0]

    supabase.table('pairing_codes').update({'claimed': True}).eq('code', submitted_hash).execute()

    raw_device_secret = security.generate_random_secret()
    secret_hash = security.get_password_hash(raw_device_secret)

    device_data = {
        'user_id': user_id,
        'nickname': payload.nickname,
        'browser': payload.browser,
        'os': payload.os,
        'secret_hash': secret_hash
    }

    device_result = supabase.table('devices').insert(device_data).execute()
    new_device = device_result.data[0]

    return {
        'device_id': new_device['id'],
        'device_secret': raw_device_secret,
        'username': profile['username']
    }