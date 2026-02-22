# Cómo poner a correr el backend

Pasos mínimos para que la API funcione y la app Flutter pueda conectarse.

---

## 1. Requisitos previos

- **Python 3.10 o 3.11** (recomendado 3.11). Comprueba: `python3 --version`
- **PostgreSQL** instalado y en ejecución, o un contenedor Docker con PostgreSQL.

---

## 2. Base de datos PostgreSQL

El backend **necesita** una base de datos llamada `cdt_biometria` y un usuario con permisos.

### Opción A: PostgreSQL instalado en tu PC

1. Inicia el servicio de PostgreSQL (según tu sistema, por ejemplo `sudo systemctl start postgresql` en Linux).
2. Crea la base de datos y el usuario (si aún no existen). En `psql` o con tu cliente:

```bash
sudo -u postgres psql
```

Dentro de `psql`:

```sql
CREATE USER postgres WITH PASSWORD 'postgres';
CREATE DATABASE cdt_biometria OWNER postgres;
\q
```

(Si el usuario `postgres` ya existe, solo crea la base: `CREATE DATABASE cdt_biometria;`.)

### Opción B: Docker

En la carpeta del proyecto (o desde cualquier sitio):

```bash
docker run --name cdt-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=cdt_biometria \
  -p 5432:5432 \
  -d postgres:16
```

Comprueba que el contenedor está en marcha: `docker ps` (debe aparecer `cdt-postgres`).

### Opción C: Stack completo con Docker Compose (recomendado)

No necesitas instalar Python ni PostgreSQL en tu PC. Todo corre en contenedores.

Desde la carpeta **`backend_cdt`**:

```bash
# Primera vez (o tras cambiar Dockerfile/dependencias)
docker compose up -d --build

# O usando el Makefile
make up
```

Esto levanta:
- **App FastAPI** en http://localhost:8000 (con `--reload` en desarrollo).
- **PostgreSQL** en el puerto 5432, con base `cdt_biometria` y usuario/contraseña `postgres`/`postgres`.
- **IA para verificación facial** (InsightFace + onnxruntime) ya instalada en la imagen; la primera vez que uses el endpoint de verificación, InsightFace puede descargar modelos (p. ej. "buffalo_l") — hace falta conexión a internet en ese momento.

**Comando para correr el backend (con Docker):**

```bash
docker compose up -d --build
```

O bien:

```bash
make up
```

**Detener (sin borrar datos):** `make stop` o `docker compose stop`  
**Iniciar de nuevo:** `make start` o `docker compose start`  
**Ver logs:** `docker compose logs -f app` o `make logs`  
**Entrar al contenedor:** `make app` o `docker compose exec app bash`  
**Conectar a PostgreSQL:** `make db` o `docker compose exec db psql -U postgres -d cdt_biometria`

---

## 3. Archivo de configuración `.env`

En la carpeta **`backend_cdt`** debe existir un archivo **`.env`** (ya está creado a partir de `.env.example`).

- Si usas la opción A o B anterior, el valor por defecto suele servir:
  - `DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/cdt_biometria?connect_timeout=3"`
- Si tu PostgreSQL usa otro usuario, contraseña o puerto, edita esa línea en **`backend_cdt/.env`**.

---

## 4. Entorno virtual e instalación de dependencias

Abre una terminal y ejecuta (en Linux/macOS; en Windows cambia `source` por la activación de tu venv):

```bash
cd backend_cdt
python3 -m venv .venv
source .venv/bin/activate   # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Con eso la API puede arrancar y guardar en la base de datos.

### (Opcional) Verificación facial real

Para que la comparación de rostros (selfie vs cédula) funcione con IA, instala además:

```bash
pip install -r requirements-ai.txt
```

Recomendado Python 3.11. Si no instalas esto, el endpoint de verificaciones responderá con error 503 al enviar fotos (el resto de la API y el health sí funcionan).

---

## 5. Arrancar el servidor

Sigue en la misma terminal, con el venv activado y dentro de **`backend_cdt`**:

```bash
python -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
```

- **`--host 0.0.0.0`** es importante si la app Flutter corre en el **emulador Android** o en otro dispositivo: así el backend acepta conexiones desde fuera de tu PC (por ejemplo a `http://10.0.2.2:8000` desde el emulador).
- Si solo pruebas desde el navegador en el mismo PC, puedes usar solo:
  `python -m uvicorn app.main:app --reload --port 8000`
  (por defecto escucha en 127.0.0.1).

Deberías ver algo como:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

---

## 6. Comprobar que el backend responde

- En el navegador: **http://localhost:8000/health**  
  Debe devolver algo como: `{"status":"ok"}`.

- Documentación de la API: **http://localhost:8000/docs**

Si esto funciona, la conexión con Flutter debería ser posible (con la URL correcta en `front_cdt/lib/config.dart`: `localhost:8000` en mismo PC, o `10.0.2.2:8000` en emulador Android).

---

## Resumen rápido

| Paso | Qué hacer |
|------|-----------|
| 1 | Tener Python 3.10+ y PostgreSQL (o Docker con Postgres). |
| 2 | Crear la base `cdt_biometria` y usuario (o contenedor con esos datos). |
| 3 | Tener el archivo `.env` en `backend_cdt` con `DATABASE_URL` correcto. |
| 4 | `cd backend_cdt` → `python3 -m venv .venv` → activar venv → `pip install -r requirements.txt` (y opcionalmente `requirements-ai.txt`). |
| 5 | `python -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0` |
| **Con Docker** | `docker compose up -d --build` (o `make up`) desde `backend_cdt`. No hace falta instalar Python ni PostgreSQL. |

Si algo falla al arrancar, el mensaje de error suele indicar si es por base de datos (conexión/credenciales) o por falta de dependencias.
