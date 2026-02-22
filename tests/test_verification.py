from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image
import pytest
from sqlalchemy.exc import OperationalError

from app.main import app
from app.db.base import Base, engine
from app.models.verification import Verification  # noqa: F401
from app.schemas.verification import Decision
from app.services.face_service import FaceComparisonResult, get_face_service
from app.services.image_service import ImageService, get_image_service


class FakeFaceService:
    # Servicio fake para evitar dependencia de InsightFace durante tests.
    def compare_faces(self, selfie_path, cedula_front_path):
        return FaceComparisonResult(
            similarity_score=0.82,
            probability_same_person=82.0,
            decision=Decision.match,
            reasons=[],
        )


def make_png_bytes(color=(100, 100, 100)) -> bytes:
    # Crea una imagen PNG valida en memoria para enviar al endpoint.
    image = Image.new("RGB", (100, 100), color=color)
    out = BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


@pytest.fixture(autouse=True)
def setup_database():
    # Prepara tablas para test. Si PostgreSQL no esta disponible, omite tests.
    try:
        Base.metadata.create_all(bind=engine)
    except OperationalError:
        pytest.skip("PostgreSQL no disponible para ejecutar tests.")
    yield


def test_create_verification_success(tmp_path):
    # Inyecta dependencias fake y usa carpeta temporal para uploads de prueba.
    app.dependency_overrides[get_face_service] = lambda: FakeFaceService()
    app.dependency_overrides[get_image_service] = lambda: ImageService(tmp_path)
    client = TestClient(app)

    response = client.post(
        "/v1/verifications",
        data={
            "first_name": "Juan",
            "last_name": "Perez",
            "document_number": "12345678",
            "birth_date": "1990-01-01",
        },
        files={
            "selfie": ("selfie.png", make_png_bytes(), "image/png"),
            "cedula_front": ("cedula.png", make_png_bytes((120, 120, 120)), "image/png"),
        },
    )

    app.dependency_overrides.clear()
    assert response.status_code == 201
    body = response.json()
    assert body["decision"] == "match"
    assert body["similarity_score"] == 0.82
    assert body["probability_same_person"] == 82.0
    assert body["verification_id"]


def test_create_verification_invalid_file_type(tmp_path):
    # Verifica rechazo de archivo no imagen por validacion de tipo.
    app.dependency_overrides[get_face_service] = lambda: FakeFaceService()
    app.dependency_overrides[get_image_service] = lambda: ImageService(tmp_path)
    client = TestClient(app)

    response = client.post(
        "/v1/verifications",
        data={
            "first_name": "Ana",
            "last_name": "Diaz",
            "document_number": "111",
            "birth_date": "1992-10-10",
        },
        files={
            "selfie": ("selfie.txt", b"not-an-image", "text/plain"),
            "cedula_front": ("cedula.png", make_png_bytes(), "image/png"),
        },
    )

    app.dependency_overrides.clear()
    assert response.status_code == 415


def test_get_verification_success(tmp_path):
    # Verifica flujo completo: crear registro y consultarlo por ID.
    app.dependency_overrides[get_face_service] = lambda: FakeFaceService()
    app.dependency_overrides[get_image_service] = lambda: ImageService(tmp_path)
    client = TestClient(app)

    create_response = client.post(
        "/v1/verifications",
        data={
            "first_name": "Laura",
            "last_name": "Ruiz",
            "document_number": "5555",
            "birth_date": "1988-02-02",
        },
        files={
            "selfie": ("selfie.png", make_png_bytes(), "image/png"),
            "cedula_front": ("cedula.png", make_png_bytes(), "image/png"),
        },
    )

    verification_id = create_response.json()["verification_id"]
    fetch_response = client.get(f"/v1/verifications/{verification_id}")

    app.dependency_overrides.clear()
    assert fetch_response.status_code == 200
    assert fetch_response.json()["verification_id"] == verification_id
