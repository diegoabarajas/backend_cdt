from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.db.base import Base, engine

# Lee y centraliza configuracion desde .env / variables de entorno.
settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Importa los modelos para registrar tablas en metadata antes de create_all.
    from app.models.verification import Verification  # noqa: F401

    # Crea tablas faltantes al iniciar la API (en PostgreSQL).
    Base.metadata.create_all(bind=engine)
    yield


# Inicializa la aplicacion FastAPI con metadata visible en Swagger.
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

# Configuracion CORS para permitir que Flutter consuma esta API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["health"])
def healthcheck() -> dict[str, str]:
    # Endpoint de monitoreo rapido para validar que el backend esta activo.
    return {"status": "ok"}


# Registra todas las rutas versionadas bajo /v1.
app.include_router(api_router, prefix=settings.api_v1_prefix)
