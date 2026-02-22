# Imagen base Python (slim para menor tamaño).
FROM python:3.12-slim

WORKDIR /app

# Dependencias del sistema: psycopg, opencv y compilación para InsightFace (Cython/C++).
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copiar e instalar dependencias (base + IA para verificación facial).
COPY requirements.txt requirements-ai.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir -r requirements-ai.txt

# Copiar el código de la aplicación.
COPY . .

# Puerto donde escucha Uvicorn.
EXPOSE 8000

# Ejecutar la API con Uvicorn (0.0.0.0 para aceptar conexiones desde fuera del contenedor).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
