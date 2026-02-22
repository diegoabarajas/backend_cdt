# Cómo ver la base de datos en Docker y las imágenes

La base de datos está en el contenedor **db**; las imágenes las guarda el contenedor **app** en disco (y en la DB solo se guardan las rutas).

---

## 1. Conectarte a PostgreSQL (consulta por terminal)

Desde la carpeta **backend_cdt** (donde está el `docker-compose.yml`):

```bash
docker compose exec db psql -U postgres -d cdt_biometria
```

Entras a la consola de PostgreSQL. Ahí puedes ejecutar SQL.

### Consultas útiles

**Listar todas las verificaciones (ID, nombre, documento, probabilidad, fecha):**
```sql
SELECT id, first_name, last_name, document_number, probability_same_person, decision, created_at
FROM verifications
ORDER BY created_at DESC;
```

**Ver una verificación concreta (incluidas rutas de las imágenes):**
```sql
SELECT * FROM verifications WHERE id = 'PEGA_AQUI_EL_UUID';
```

**Solo los IDs generados:**
```sql
SELECT id, created_at FROM verifications ORDER BY created_at DESC;
```

Para salir de `psql`: escribe `\q` y Enter.

---

## 2. Consultar la DB desde tu PC (sin entrar a psql)

Un solo comando que imprime la lista en la terminal:

```bash
cd backend_cdt
docker compose exec db psql -U postgres -d cdt_biometria -c "SELECT id, first_name, last_name, document_number, probability_same_person, decision, created_at FROM verifications ORDER BY created_at DESC;"
```

Para ver una fila con todas las columnas (incluidas rutas de imágenes):

```bash
docker compose exec db psql -U postgres -d cdt_biometria -c "SELECT * FROM verifications ORDER BY created_at DESC LIMIT 1;"
```

---

## 3. Dónde están las imágenes

Las imágenes **no están dentro de la base de datos**; en la DB solo se guardan las **rutas** (columnas `selfie_path` y `cedula_front_path`).

Los archivos están en el **disco del backend**. Con el `docker-compose` actual el proyecto está montado en el contenedor (`.:/app`), así que en tu **PC** las carpetas son:

- **Selfies:** `backend_cdt/app/data/uploads/selfies/`
- **Cédulas:** `backend_cdt/app/data/uploads/cedulas/`

Cada archivo tiene un nombre tipo `abc123def456.jpg` (UUID hexadecimal). La ruta completa que ves en la DB (por ejemplo `/app/data/uploads/selfies/abc123.jpg`) en tu PC es:

- Selfie: `backend_cdt/app/data/uploads/selfies/abc123.jpg`
- Cédula: `backend_cdt/app/data/uploads/cedulas/def456.jpg`

Abre esas carpetas con el explorador de archivos o con cualquier visor de imágenes; el nombre del archivo coincide con el que aparece en `selfie_path` / `cedula_front_path` (sin el directorio).

---

## 4. Resumen rápido

| Qué quieres hacer | Cómo |
|-------------------|------|
| Ver IDs y datos en la DB | `docker compose exec db psql -U postgres -d cdt_biometria` y luego el `SELECT` que quieras, o el comando `-c "SELECT ..."` desde la terminal. |
| Ver la ruta de las imágenes de una verificación | `SELECT selfie_path, cedula_front_path FROM verifications WHERE id = 'UUID';` |
| Abrir las imágenes en tu PC | Ir a `backend_cdt/app/data/uploads/selfies/` y `backend_cdt/app/data/uploads/cedulas/` y abrir el archivo que coincida con el nombre de la ruta. |
