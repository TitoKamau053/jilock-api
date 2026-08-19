# src/api/__init__.py
from fastapi import APIRouter
from .verification import router as verification_router
from .gamification import router as gamification_router

# Create a master API router
api_router = APIRouter()

# Include sub-routers
api_router.include_router(verification_router)
api_router.include_router(gamification_router)