from fastapi import APIRouter
from app.core.config import settings
from app.api.endpoints import auth, devices, links, pairing, webhooks
from app.db.db import get_supabase
import time

router = APIRouter()

@router.get('/health', tags=['Health'])
async def health_check():
    """
    Health check endpoint intended to be called by a cron job every few minutes.
    Performs a lightweight DB query to keep both the Render API and the Supabase
    database active, preventing them from pausing due to inactivity.
    """
    db_status = 'unknown'
    db_latency_ms = None

    try:
        supabase = get_supabase()
        start = time.monotonic()
        # Lightweight ping: fetch a single row from any table using count
        supabase.table('devices').select('id', count='exact').limit(1).execute()
        db_latency_ms = round((time.monotonic() - start) * 1000, 2)
        db_status = 'healthy'
    except Exception as e:
        db_status = f'unhealthy: {str(e)}'

    return {
        'status': 'healthy' if db_status == 'healthy' else 'degraded',
        'app_name': settings.APP_NAME,
        'environment': settings.ENV,
        'database': {
            'status': db_status,
            'latency_ms': db_latency_ms,
        },
    }

router.include_router(auth.router, prefix='/auth', tags=['Authentication'])
router.include_router(devices.router, prefix='/devices', tags=['Devices'])
router.include_router(links.router, prefix='/links', tags=['Links'])
router.include_router(pairing.router, prefix='/pairing', tags=['Pairing'])
router.include_router(webhooks.router, prefix='/webhooks', tags=['Webhooks'])