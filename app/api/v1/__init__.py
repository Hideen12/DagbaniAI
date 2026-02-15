"""
API v1 Router
"""

from fastapi import APIRouter
from app.api.v1 import auth, submissions, moderation, admin, training

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(submissions.router, prefix="/submissions", tags=["Submissions"])
api_router.include_router(moderation.router, prefix="/moderation", tags=["Moderation"])
api_router.include_router(admin.router, prefix="/admin", tags=["Administration"])
api_router.include_router(training.router, prefix="/training", tags=["AI Training"])


