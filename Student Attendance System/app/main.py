from fastapi import FastAPI
from app.api.v1.api import api_router
from app.core.config import settings
from app.services.user_service import user_service

app = FastAPI(title=settings.PROJECT_NAME)

user_service.seed_demo_data()
app.include_router(api_router)