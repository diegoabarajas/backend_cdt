from datetime import datetime

from sqlalchemy import DateTime, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.db.base import Base


class Verification(Base):
    # Nombre real de la tabla en PostgreSQL.
    __tablename__ = "verifications"

    # UUID de la validacion (guardado como string para simplicidad).
    id: Mapped[str] = mapped_column(String(36), primary_key=True, index=True)

    # Datos basicos del solicitante (capturados desde Flutter).
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    document_number: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    birth_date: Mapped[str] = mapped_column(String(20), nullable=False)

    # Rutas locales de las imagenes almacenadas.
    selfie_path: Mapped[str] = mapped_column(Text, nullable=False)
    cedula_front_path: Mapped[str] = mapped_column(Text, nullable=False)

    # Resultado del motor biometrico.
    similarity_score: Mapped[float] = mapped_column(Float, nullable=False)
    probability_same_person: Mapped[float] = mapped_column(Float, nullable=False)
    decision: Mapped[str] = mapped_column(String(20), nullable=False)
    reasons: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Timestamp de auditoria generado por la base de datos.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
