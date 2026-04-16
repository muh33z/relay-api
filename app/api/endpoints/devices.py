from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from datetime import datetime, timezone
from app.api import deps
from app.db.db import get_supabase
from app.schemas.device import DeviceRead, DeviceUpdate

router = APIRouter()

@router.get('/', response_model=List[DeviceRead])
async def get_my_devices(user = Depends(deps.get_current_user)):
    supabase = get_supabase()

    response = supabase.table('devices') \
        .select('*') \
        .eq('user_id', user.id) \
        .order('last_seen_at', desc=True) \
        .execute()

    return response.data

@router.patch('/{device_id}', response_model=DeviceRead)
async def rename_device(device_id: str, payload: DeviceUpdate, user = Depends(deps.get_current_user)):
    supabase = get_supabase()

    response = supabase.table('devices') \
        .update({'nickname': payload.nickname}) \
        .eq('id', device_id) \
        .eq('user_id', user.id) \
        .execute()
    
    if not response.data:
        raise HTTPException(status_code=404, detail='Device not found or unauthorized')

    return response.data[0]

@router.delete('/{device_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(device_id: str, user = Depends(deps.get_current_user)):
    supabase = get_supabase()

    response = supabase.table('devices') \
        .delete() \
        .eq('id', device_id) \
        .eq('user_id', user.id) \
        .execute()
    
    if not response.data:
        raise HTTPException(status_code=404, detail='Device not found or unauthorized')
    
    return None

@router.patch('/me/heartbeat', response_model=DeviceRead)
async def device_heartbeat(device: dict = Depends(deps.get_current_device)):
    supabase = get_supabase()

    response = supabase.table('devices') \
        .update({'last_seen_at': datetime.now(timezone.utc).isoformat()}) \
        .eq('id', device['device_id']) \
        .execute()
    
    return response.data[0]