from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class Decision(str, Enum):
    # Match: alta probabilidad de misma persona.
    match = "match"
    # Review: zona gris, se recomienda revision manual.
    review = "review"
    # No match: baja probabilidad de misma persona.
    no_match = "no_match"


class VerificationResponse(BaseModel):
    # Identificador unico para consultar el resultado luego.
    verification_id: UUID

    # Puntajes devueltos por el motor de comparacion.
    similarity_score: float = Field(ge=0, le=1)
    probability_same_person: float = Field(ge=0, le=100)
    decision: Decision
    reasons: list[str] = Field(default_factory=list)


class VerificationRecordResponse(VerificationResponse):
    # Datos basicos asociados al resultado.
    first_name: str
    last_name: str
    document_number: str
    birth_date: str

    # Fecha en que se almaceno el resultado.
    created_at: datetime
