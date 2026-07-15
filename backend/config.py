from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    backend_port: int = 7865
    frontend_origin: str = "http://localhost:3453"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
