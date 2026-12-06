from fastapi import APIRouter

from app.api.v1 import admin, auth, dashboard, education, intelligence, profile, scans

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(scans.router)
api_router.include_router(dashboard.router)
api_router.include_router(intelligence.router)
api_router.include_router(education.router)
api_router.include_router(profile.router)
api_router.include_router(admin.router)
