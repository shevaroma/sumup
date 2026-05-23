from fastapi import APIRouter

from routers.salons import router as salons_router

api_router = APIRouter()
api_router.include_router(salons_router)
