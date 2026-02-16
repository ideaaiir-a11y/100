from fastapi import APIRouter
from app.api.v1.endpoints import auth, interactions, masterpieces

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["authentication"])
router.include_router(interactions.router, prefix="/interactions", tags=["interactions"])
router.include_router(masterpieces.router, prefix="/masterpieces", tags=["masterpieces"])
