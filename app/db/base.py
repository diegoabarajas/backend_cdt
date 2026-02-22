from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.core.config import get_settings

# Carga la configuracion global de la aplicacion (incluye DATABASE_URL).
settings = get_settings()

# Crea el engine de SQLAlchemy apuntando a PostgreSQL.
# pool_pre_ping evita errores con conexiones caidas en entornos reales.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 3},
)

# Fabrica de sesiones para transacciones por request.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base declarativa para definir modelos ORM.
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    # Dependencia de FastAPI: abre sesion por request y cierra al finalizar.
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
