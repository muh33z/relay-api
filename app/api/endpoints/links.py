from fastapi import APIRouter, Depends, HTTPException, status, Request
from app.schemas.link import LinkCreate, LinkRead
from app.api import deps
from app.services.link_service import link_service
from app.db.db import get_supabase
from typing import List
from datetime import datetime
from sse_starlette.sse import EventSourceResponse
from app.core.sse_manager import sse_manager
import asyncio
import json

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
        .select('*, devices:target_id(*)') \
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

@router.get('/stream')
async def stream_links(request: Request, current_device: dict = Depends(deps.get_current_device)):
    device_id = current_device['id']
    user_id = current_device['user_id']

    supabase = get_supabase()

    supabase.table('devices').update({'last_seen_at': 'now()'}).eq('id', device_id).execute()

    queue = await sse_manager.subscribe(device_id)

    async def event_generator():
        try:
            pending_links = supabase.table('links_queue') \
                .select('*') \
                .eq('target_id', device_id) \
                .eq('status', 'pending') \
                .execute()
            
            for link in pending_links.data:
                yield {
                    'event': 'new_link',
                    'data': json.dumps({
                        'id': link['id'],
                        'url': link['url'],
                        'title': link['title']
                    })
                }
            
            while True:
                if await request.is_disconnected():
                    break

                try:
                    link_data = await asyncio.wait_for(queue.get(), timeout=15.0)
                    yield {
                        'event': 'new_link',
                        'data': json.dumps(link_data)
                    }
                except asyncio.TimeoutError:
                    supabase.table('devices').update({'last_seen_at': 'now()'}).eq('id', device_id).execute()
                    yield {'comment': 'keep-alive'}
        
        finally:
            sse_manager.unsubscribe(device_id, queue)
    
    return EventSourceResponse(event_generator())