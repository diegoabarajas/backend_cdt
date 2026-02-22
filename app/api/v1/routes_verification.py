from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.models.verification import Verification
from app.schemas.verification import VerificationRecordResponse, VerificationResponse
from app.services.face_service import FaceService, get_face_service
from app.services.image_service import ImageService, get_image_service

# Router versionado para endpoints de validacion biometrica.
router = APIRouter(prefix="/verifications", tags=["verifications"])


@router.post("", response_model=VerificationResponse, status_code=status.HTTP_201_CREATED)
async def create_verification(
    first_name: str = Form(...),
    last_name: str = Form(...),
    document_number: str = Form(...),
    birth_date: str = Form(...),
    selfie: UploadFile = File(...),
    cedula_front: UploadFile = File(...),
    image_service: ImageService = Depends(get_image_service),
    face_service: FaceService = Depends(get_face_service),
    db: Session = Depends(get_db),
) -> VerificationResponse:
    # 1) Genera ID unico de la validacion.
    verification_id = uuid4()

    # 2) Valida y almacena imagenes en disco local.
    selfie_path = await image_service.validate_and_store(selfie, "selfies")
    cedula_path = await image_service.validate_and_store(cedula_front, "cedulas")

    # 3) Ejecuta comparacion biometrica (selfie vs foto en cedula).
    result = face_service.compare_faces(selfie_path=selfie_path, cedula_front_path=cedula_path)

    # 4) Persiste resultado en PostgreSQL para trazabilidad.
    verification = Verification(
        id=str(verification_id),
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        document_number=document_number.strip(),
        birth_date=birth_date.strip(),
        selfie_path=str(selfie_path),
        cedula_front_path=str(cedula_path),
        similarity_score=result.similarity_score,
        probability_same_person=result.probability_same_person,
        decision=result.decision.value,
        reasons="; ".join(result.reasons) if result.reasons else None,
    )
    db.add(verification)
    db.commit()

    # 5) Responde al cliente Flutter con score/probabilidad/decision.
    return VerificationResponse(
        verification_id=verification_id,
        similarity_score=result.similarity_score,
        probability_same_person=result.probability_same_person,
        decision=result.decision,
        reasons=result.reasons,
    )


@router.get("/{verification_id}", response_model=VerificationRecordResponse)
def get_verification(
    verification_id: UUID,
    db: Session = Depends(get_db),
) -> VerificationRecordResponse:
    # Busca una verificacion existente por su UUID.
    record = db.get(Verification, str(verification_id))
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Verification {verification_id} no existe.",
        )

    # Convierte el registro de BD al schema de salida para API.
    return VerificationRecordResponse(
        verification_id=UUID(record.id),
        first_name=record.first_name,
        last_name=record.last_name,
        document_number=record.document_number,
        birth_date=record.birth_date,
        similarity_score=record.similarity_score,
        probability_same_person=record.probability_same_person,
        decision=record.decision,
        reasons=record.reasons.split("; ") if record.reasons else [],
        created_at=record.created_at,
    )
