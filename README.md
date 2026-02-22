# Backend CDT Biometria (Python)

Backend en Python para prueba tecnica: recibe datos basicos, selfie y foto frontal de cedula, y devuelve probabilidad de que sea la misma persona.

## 1) Requisitos

- Python 3.10+ (recomendado 3.11)
- Windows/Linux/macOS
- PostgreSQL 14+ (local o en Docker)

## 2) Instalacion

```bash
cd backend_cdt
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Nota importante para biometria real con InsightFace:
- Recomendado `Python 3.11` o `3.12`.
- En `Python 3.13` puede fallar la compilacion de `insightface` en Windows.
- Dependencias base (API, validaciones, tests): `requirements.txt`.
- Dependencias de IA facial real: `requirements-ai.txt`.
- Para habilitar comparacion facial real:
  - `pip install -r requirements-ai.txt`

## 3) Configurar PostgreSQL

Opcion A (PostgreSQL instalado local):
- Crea una base de datos llamada `cdt_biometria`.
- Configura usuario/password con permisos de lectura/escritura.

Opcion B (Docker rapido):

```bash
docker run --name cdt-postgres ^
  -e POSTGRES_USER=postgres ^
  -e POSTGRES_PASSWORD=postgres ^
  -e POSTGRES_DB=cdt_biometria ^
  -p 5432:5432 ^
  -d postgres:16
```

Luego copia `.env.example` como `.env` y ajusta:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/cdt_biometria?connect_timeout=3
```

## 4) Ejecutar API

```bash
python -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
```

Usa `--host 0.0.0.0` para que la app Flutter en el emulador Android (10.0.2.2:8000) pueda conectarse. Desde la carpeta backend_cdt también puedes ejecutar: `./ejecutar_backend.sh`

Endpoints:

- `GET /health`
- `POST /v1/verifications`
- `GET /v1/verifications/{verification_id}`
- Swagger: `http://localhost:8000/docs`

## 5) Request desde Flutter (form-data)

Campos de texto:

- `first_name`
- `last_name`
- `document_number`
- `birth_date`

Archivos:

- `selfie` (JPG/PNG)
- `cedula_front` (JPG/PNG)

Ejemplo con curl:

```bash
curl -X POST "http://localhost:8000/v1/verifications" \
  -F "first_name=Juan" \
  -F "last_name=Perez" \
  -F "document_number=123456789" \
  -F "birth_date=1990-01-01" \
  -F "selfie=@./samples/selfie.jpg" \
  -F "cedula_front=@./samples/cedula_front.jpg"
```

## 6) Respuesta esperada

```json
{
  "verification_id": "uuid",
  "similarity_score": 0.81,
  "probability_same_person": 81.0,
  "decision": "match",
  "reasons": []
}
```

## 7) Umbrales demo

- `>= 0.65`: `match`
- `0.45 - 0.64`: `review`
- `< 0.45`: `no_match`

## 8) Notas de prueba tecnica

- Totalmente gratis (sin API cloud paga).
- Persistencia en PostgreSQL para trazabilidad de validaciones.
- InsightFace puede descargar modelos en primera ejecucion.
- En entorno real se recomienda agregar liveness y controles antifraude avanzados.

## 9) Tests

```bash
python -m pytest -q
```
