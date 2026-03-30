from fastapi import APIRouter
from .health_route import router as health_route
from .interview_route import router as interview_route


api_router= APIRouter()
api_router.include_router(health_route,prefix="/health",tags=['Health'])
api_router.include_router(interview_route,prefix="/interview",tags=['Interview'])

# export main router for server
__all__ = ['api_router']
