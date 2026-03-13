from fastapi import APIRouter

from src.email_sender.router import router as email_sender_router

api_router = APIRouter()
api_router.include_router(email_sender_router)

