from fastapi import APIRouter
from .endpoints import auth, user

api_router = APIRouter()

api_router.include_router(auth.router, tags=["Login"])
api_router.include_router(user.router, prefix="/user", tags=["User"])