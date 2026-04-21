from fastapi import FastAPI
from app.core.config import settings
from app.core.middleware import setup_middleware
from app.api.router import router

app = FastAPI(
    title=settings.APP_NAME,
    description='Link sharing'
)

setup_middleware(app)

app.include_router(router, prefix='/api')

@app.get('/')
async def root():
    return {'message': 'Welcome to Relay API'}