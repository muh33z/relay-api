from fastapi import APIRouter
from app.core.config import settings
from app.api.endpoints import auth, devices, links, pairing, webhooks

router = APIRouter()

@router.get('/health', tags=['Health'])
async def health_check():
    return {
        'status': 'healthy',
        'app_name': settings.APP_NAME,
        'environment': settings.ENV
    }

router.include_router(auth.router, prefix='/auth', tags=['Authentication'])
router.include_router(devices.router, prefix='/devices', tags=['Devices'])
router.include_router(links.router, prefix='/links', tags=['Links'])
router.include_router(pairing.router, prefix='/pairing', tags=['Pairing'])
router.include_router(webhooks.router, prefix='/webhooks', tags=['Webhooks'])