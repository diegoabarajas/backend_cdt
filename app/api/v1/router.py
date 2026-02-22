from fastapi import APIRouter

from app.api.v1.routes_verification import router as verification_router

# Router raiz de la version v1.
api_router = APIRouter()

# Registra endpoints de verificacion biometrica.
api_router.include_router(verification_router)
