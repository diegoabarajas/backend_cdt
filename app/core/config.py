from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Nombre y version de la API para documentacion Swagger/OpenAPI.
    app_name: str = "CDT Biometrics Backend"
    app_version: str = "0.1.0"

    # Modo debug para desarrollo local.
    debug: bool = False

    # Prefijo base para versionar endpoints (ejemplo: /v1/verifications).
    api_v1_prefix: str = "/v1"

    # Reglas de validacion de archivos de imagen recibidos.
    max_upload_size_mb: int = 5
    allowed_image_types: tuple[str, ...] = ("jpg", "jpeg", "png")

    # Configuracion CORS para permitir consumo desde Flutter/web durante la demo.
    cors_origins: tuple[str, ...] = ("*",)

    # URL de PostgreSQL (por defecto local). Se puede sobreescribir por variable
    # de entorno DATABASE_URL sin tocar codigo.
    database_url: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/cdt_biometria"
        "?connect_timeout=3"
    )

    # Carpeta local donde se almacenan los archivos subidos.
    upload_dir: str = "app/data/uploads"

    # Pydantic lee automaticamente valores desde .env.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @property
    def absolute_upload_dir(self) -> Path:
        # Garantiza que la carpeta de carga exista antes de guardar archivos.
        uploads = Path(self.upload_dir).resolve()
        uploads.mkdir(parents=True, exist_ok=True)
        return uploads


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    # Cachea una sola instancia de configuracion para toda la app.
    return Settings()
