from fastapi import APIRouter, Header, HTTPException
from app.core.sse_manager import sse_manager

router = APIRouter()

@router.post('/supabase-link-trigger')
async def supabase_webhook(payload: dict, x_webhook_secret: str = Header(None)):
    record = payload.get('record', {})

    if payload.get('type') == 'INSERT' and record.get('status') == 'pending':
        target_device_id = record.get('target_id')

        await sse_manager.broadcast_to_device(target_device_id, {
            'id': record.get('id'),
            'url': record.get('url'),
            'title': record.get('title')
        })
    
    return {'status': 'ok'}