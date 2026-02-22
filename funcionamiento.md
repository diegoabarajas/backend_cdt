# Funcionamiento del Proyecto (Backend Python + Flutter + PostgreSQL)

## 1. Objetivo general

Este proyecto implementa un backend en Python para una app móvil en Flutter que realiza validación de identidad básica para un flujo tipo CDT:

1. Captura datos básicos del usuario.
2. Captura una foto del rostro (selfie).
3. Captura una foto frontal de la cédula (donde se vea la foto del documento).
4. Compara ambos rostros con IA.
5. Devuelve un nivel de probabilidad de que sea la misma persona.
6. Guarda todo el resultado en PostgreSQL para trazabilidad.

---

## 2. Componentes del sistema

### Backend (Python / FastAPI)
- Expone endpoints HTTP para que Flutter envíe datos e imágenes.
- Valida archivos (tipo, tamaño y formato real).
- Ejecuta la lógica biométrica con IA.
- Guarda resultados y metadatos en base de datos.

### IA (InsightFace)
- Detecta rostro en selfie.
- Detecta rostro en foto de cédula frontal.
- Genera embeddings faciales.
- Calcula similitud y probabilidad.
- Devuelve decisión: `match`, `review` o `no_match`.

### Base de datos (PostgreSQL)
- Persiste cada verificación.
- Permite consultar resultados por `verification_id`.
- Brinda historial de validaciones para auditoría.

### Cliente móvil (Flutter)
- Captura formulario + imágenes.
- Envía solicitud multipart al backend.
- Muestra resultado de probabilidad y decisión.

---

## 3. Flujo completo de negocio

1. Flutter arma un formulario con:
   - `first_name`
   - `last_name`
   - `document_number`
   - `birth_date`
   - archivo `selfie`
   - archivo `cedula_front`
2. Flutter envía un `POST` a `/v1/verifications`.
3. Backend valida que ambos archivos sean imágenes válidas JPG/PNG y cumplan tamaño permitido.
4. Backend guarda imágenes en disco local en carpetas separadas (`selfies` y `cedulas`).
5. Backend ejecuta la comparación facial.
6. Backend transforma el resultado a:
   - `similarity_score` (0 a 1)
   - `probability_same_person` (0 a 100)
   - `decision` (`match`, `review`, `no_match`)
7. Backend guarda el registro en PostgreSQL.
8. Backend responde JSON con el resultado.
9. Flutter puede consultar después el resultado por ID con `GET /v1/verifications/{verification_id}`.

---

## 4. Estructura funcional del backend

- `app/main.py`: arranque de la API, CORS, healthcheck y creación de tablas.
- `app/core/config.py`: configuración central (`DATABASE_URL`, CORS, límites, etc.).
- `app/db/base.py`: engine y sesiones SQLAlchemy conectadas a PostgreSQL.
- `app/models/verification.py`: modelo ORM de la tabla `verifications`.
- `app/api/v1/routes_verification.py`: endpoints de creación y consulta.
- `app/services/image_service.py`: validación y guardado de imágenes.
- `app/services/face_service.py`: lógica biométrica con IA.
- `app/schemas/verification.py`: contratos de entrada/salida para la API.

---

## 5. Cómo se conecta Flutter con el backend

### Qué debe enviar Flutter
- Tipo de request: `multipart/form-data`.
- Método: `POST`.
- URL: `http://<IP_O_HOST_BACKEND>:8000/v1/verifications`.
- Campos de texto:
  - `first_name`
  - `last_name`
  - `document_number`
  - `birth_date`
- Archivos:
  - `selfie` (imagen del rostro)
  - `cedula_front` (imagen frontal de cédula con foto visible)

### Qué recibe Flutter
Respuesta JSON con:
- `verification_id`
- `similarity_score`
- `probability_same_person`
- `decision`
- `reasons`

### Recomendaciones para Flutter
- Validar que haya ambas imágenes antes de enviar.
- Comprimir imágenes sin perder demasiada calidad.
- Manejar errores HTTP:
  - `415`: formato inválido
  - `413`: archivo muy grande
  - `422`: problema en detección facial
  - `503`: servicio IA no disponible
- Mostrar mensajes claros al usuario final.

---

## 6. Cómo se conecta el backend con PostgreSQL

### Variable clave
El backend usa `DATABASE_URL` desde `.env`.

Formato:
`postgresql+psycopg://usuario:password@host:puerto/base_de_datos?connect_timeout=3`

Ejemplo:
`postgresql+psycopg://postgres:postgres@localhost:5432/cdt_biometria?connect_timeout=3`

### Funcionamiento interno
1. `config.py` lee `DATABASE_URL`.
2. `db/base.py` crea `engine` SQLAlchemy para PostgreSQL.
3. `main.py` ejecuta `Base.metadata.create_all(...)` al iniciar para crear tablas faltantes.
4. Cada request usa una sesión de DB (`get_db`) para insertar/consultar datos.

### Tabla principal
La tabla `verifications` guarda:
- identificador de verificación
- datos básicos
- rutas de imágenes
- score/probabilidad/decisión
- fecha de creación

---

## 7. Umbrales de decisión actuales (demo)

- `>= 0.65`: `match`
- `0.45 - 0.64`: `review`
- `< 0.45`: `no_match`

Nota: estos umbrales son de demo y deben calibrarse con datos reales.

---

## 8. Requisitos para que todo funcione en demo

1. PostgreSQL activo.
2. `DATABASE_URL` correcta.
3. Backend levantado en puerto accesible para Flutter.
4. Dependencias base instaladas.
5. Para IA real, instalar dependencias de `requirements-ai.txt` (recomendado Python 3.11/3.12).

---

## 9. Checklist rápido de integración

- [ ] PostgreSQL corriendo y base `cdt_biometria` creada.
- [ ] Archivo `.env` configurado con `DATABASE_URL`.
- [ ] Backend iniciado sin errores y `/health` responde `ok`.
- [ ] Flutter envía multipart con campos e imágenes correctos.
- [ ] Se recibe respuesta con `verification_id` y `probability_same_person`.
- [ ] Se puede consultar luego por `GET /v1/verifications/{verification_id}`.

---

## 10. Estado actual del proyecto

El backend ya está preparado para:
- integración con Flutter por API REST,
- persistencia en PostgreSQL,
- validación facial 1:1 con probabilidad,
- trazabilidad básica para demo técnica.

Para entorno productivo, los próximos pasos recomendados son:
- autenticación/autorización de API,
- liveness y antifraude,
- cifrado y políticas de retención de datos,
- observabilidad y despliegue controlado.
