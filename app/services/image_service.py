from io import BytesIO
from pathlib import Path
from uuid import uuid4

import filetype
from fastapi import HTTPException, UploadFile, status
from PIL import Image

from app.core.config import get_settings

settings = get_settings()


class ImageService:
    def __init__(self, upload_dir: Path):
        # Directorio base de almacenamiento local de archivos.
        self.upload_dir = upload_dir

        # Reglas de validacion tomadas desde configuracion central.
        self.max_size_bytes = settings.max_upload_size_mb * 1024 * 1024
        self.allowed_types = set(settings.allowed_image_types)

    async def validate_and_store(self, upload: UploadFile, bucket: str) -> Path:
        # Lee todo el archivo para poder validar tamaño y tipo real.
        content = await upload.read()
        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Archivo vacio: {upload.filename}",
            )
        if len(content) > self.max_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Archivo excede {settings.max_upload_size_mb}MB: {upload.filename}",
            )

        # Valida tipo real por firma binaria (no confia en extension/nombre).
        guessed = filetype.guess(content)
        if not guessed or guessed.extension.lower() not in self.allowed_types:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"Formato no permitido para {upload.filename}. Solo JPG/PNG.",
            )

        # Verifica que el contenido sea una imagen legible.
        self._verify_image(content, upload.filename or "imagen")

        # Si pasa validaciones, guarda archivo y retorna ruta.
        return self._store_file(content, guessed.extension.lower(), bucket)

    @staticmethod
    def _verify_image(content: bytes, filename: str) -> None:
        try:
            image = Image.open(BytesIO(content))
            image.verify()
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Imagen invalida o corrupta: {filename}",
            ) from exc

    def _store_file(self, content: bytes, extension: str, bucket: str) -> Path:
        # Organiza archivos por "bucket" (ej. selfies, cedulas).
        target_dir = self.upload_dir / bucket
        target_dir.mkdir(parents=True, exist_ok=True)

        # Evita colisiones usando nombres unicos UUID.
        destination = target_dir / f"{uuid4().hex}.{extension}"
        destination.write_bytes(content)
        return destination


def get_image_service() -> ImageService:
    # Proveedor de dependencia para FastAPI.
    return ImageService(settings.absolute_upload_dir)
