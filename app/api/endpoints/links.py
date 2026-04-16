from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.link import LinkCreate, LinkRead
from app.api import deps
from app.services.link_service import link_service
from app.db.db import get_supabase
from typing import List
from datetime import datetime

router = APIRouter()

@router.post('/send', response_model=List[LinkRead])
async def send_new_link(
    link_in: LinkCreate,
    user=Depends(deps.get_current_user)
):
    """
    Endpoint for the PWA to relay a link to one or more devices
    """
    try:
        created_links = await link_service.create_relay_links(link_in, user.id)
        return created_links
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get('/history', response_model=List[LinkRead])
async def get_my_history(user=Depends(deps.get_current_user)):
    """
    Returns the user's full history across all devices
    """
    supabase = get_supabase()

    response = supabase.table('links_queue') \
        .select('*, devices!inner(user_id)') \
        .eq('devices.user_id', user.id) \
        .order('created_at', desc=True) \
        .execute()
    
    return response.data

@router.get('/pending', response_model=list[LinkRead])
async def get_pending_links(device: dict = Depends(deps.get_current_device)):
    """
    Called by the extension to 'catch up' on links missed while offline
    """
    supabase = get_supabase()

    response = supabase.table('links_queue') \
        .select('*') \
        .eq('target_id', device['id']) \
        .eq('status', 'pending') \
        .order('created_at', desc=True) \
        .execute()
    
    return response.data

@router.patch('/{link_id}/opened', response_model=LinkRead)
async def mark_link_as_opened(link_id: str, device: dict = Depends(deps.get_current_device)):
    """
    Called by the extension immediately after it opens a tab
    """
    supabase = get_supabase()

    response = supabase.table('links_queue') \
        .update({
            'status': 'opened',
            'opened_at': datetime.now().isoformat()
        }) \
        .eq('id', link_id) \
        .eq('target_id', device['id']) \
        .execute()
    
    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Link not found or not assigned to this device'
        )
    
    return response.data[0]