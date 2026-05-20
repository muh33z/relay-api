from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = 'Relay'
    ENV: str = 'development'

    FRONTEND_ORIGINS: List[str] =[
        'http://localhost:3000',
        'https://relay-link-sharing.vercel.app',
        'chrome-extension://noelmimbjjmnnkoacpafjcjlpenhilab'
    ]

    SUPABASE_URL: str
    SUPABASE_KEY: str


    class Config:
        env_file = '.env'
        case_sensitive = True


settings = Settings()