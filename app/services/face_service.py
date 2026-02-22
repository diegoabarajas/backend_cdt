from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from fastapi import HTTPException, status

from app.schemas.verification import Decision


@dataclass
class FaceComparisonResult:
    # Score normalizado 0..1 derivado de similitud coseno.
    similarity_score: float
    # Probabilidad en porcentaje 0..100 para exponer a cliente.
    probability_same_person: float
    # Clasificacion final segun umbrales definidos.
    decision: Decision
    # Campo abierto para razones adicionales (calidad, deteccion, etc.).
    reasons: list[str]


class FaceService:
    def __init__(self) -> None:
        try:
            # Import lazy: evita romper toda la app si la libreria IA no esta instalada.
            from insightface.app import FaceAnalysis
        except Exception as exc:
            raise RuntimeError(
                "InsightFace no esta disponible en este entorno. Usa Python 3.11/3.12 "
                "e instala requirements-ai.txt para habilitar verificacion real."
            ) from exc

        # Inicializa modelo de analisis facial con proveedor CPU.
        self._app: Any = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
        self._app.prepare(ctx_id=0, det_size=(640, 640))

    def compare_faces(self, selfie_path: Path, cedula_front_path: Path) -> FaceComparisonResult:
        # 1) Carga imagenes desde disco.
        selfie_image = self._load_image(selfie_path)
        cedula_image = self._load_image(cedula_front_path)

        # 2) Detecta rostro y obtiene embeddings faciales.
        selfie_faces = self._app.get(selfie_image)
        cedula_faces = self._app.get(cedula_image)

        # 3) Requiere exactamente un rostro por imagen.
        self._validate_single_face(selfie_faces, "selfie")
        self._validate_single_face(cedula_faces, "cedula_front")

        # 4) Compara embeddings usando similitud coseno.
        selfie_emb = selfie_faces[0].embedding
        cedula_emb = cedula_faces[0].embedding
        cosine = self._cosine_similarity(selfie_emb, cedula_emb)

        # 5) Convierte rango coseno [-1,1] a [0,1] y luego a porcentaje.
        similarity = (cosine + 1.0) / 2.0
        probability = round(similarity * 100.0, 2)
        decision = self._decision_from_score(similarity)
        return FaceComparisonResult(
            similarity_score=round(similarity, 4),
            probability_same_person=probability,
            decision=decision,
            reasons=[],
        )

    @staticmethod
    def _load_image(path: Path) -> np.ndarray:
        # OpenCV retorna None cuando no logra abrir la imagen.
        image = cv2.imread(str(path))
        if image is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No se pudo leer la imagen: {path.name}",
            )
        return image

    @staticmethod
    def _validate_single_face(faces: list, image_label: str) -> None:
        # Este MVP compara 1:1; no permite 0 o multiples rostros.
        if len(faces) == 0:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"No se detecto rostro en {image_label}.",
            )
        if len(faces) > 1:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Se detectaron multiples rostros en {image_label}.",
            )

    @staticmethod
    def _cosine_similarity(v1: np.ndarray, v2: np.ndarray) -> float:
        # Normaliza vectores y calcula coseno para medir cercania de identidad.
        v1_norm = np.linalg.norm(v1)
        v2_norm = np.linalg.norm(v2)
        if v1_norm == 0 or v2_norm == 0:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No fue posible calcular embeddings faciales validos.",
            )
        return float(np.dot(v1, v2) / (v1_norm * v2_norm))

    @staticmethod
    def _decision_from_score(similarity_score: float) -> Decision:
        # Umbrales iniciales para demo tecnica.
        if similarity_score >= 0.65:
            return Decision.match
        if similarity_score >= 0.45:
            return Decision.review
        return Decision.no_match


_face_service_instance: FaceService | None = None


def get_face_service() -> FaceService:
    # Singleton simple para no reinicializar modelo en cada request.
    global _face_service_instance
    if _face_service_instance is None:
        try:
            _face_service_instance = FaceService()
        except RuntimeError as exc:
            # Traduce error de infraestructura a respuesta HTTP controlada.
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=str(exc),
            ) from exc
    return _face_service_instance
