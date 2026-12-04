# RAG SITE

Proyecto de construcción de sitos utilizando RAG.


## Backend

### Requisitos:

- Instalar python 3.10 o superior
- Crear entorno virtual con el siguiente comando:

```
cd [carpeta del proyecto]
python3.10 -m venv venv
```

### Activar entorno

- En windows: .\venv\Scripts\activate
- En linux: . venv/bin/activate

### Instalar librerias

- Activar entorno (paso anterior)

- Actualizar PIP

```
pip install --upgrade pip
```

- Instalar librerías

```
pip install -r requirements.txt
```

### Configurar

Copiar `.env.example` como `.env` y completar `OPENAI_API_KEY`.

### Para ejecutar

- Indexar los documentos de `docs/` (la primera vez, y cada vez que cambien los documentos o el modelo de embeddings):
```
python ingest.py
```

- Levantar la API (documentación interactiva en http://127.0.0.1:8000/docs):
```
fastapi dev app.py
```

### Tests
```
pip install -r requirements-dev.txt
pytest
```

### Deploy (Render)

- Root Directory: `backend`
- Build Command:
```
pip install -r requirements.txt && python ingest.py
```
- Start Command:
```
uvicorn app:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips="*"
```
- Variables de entorno: `OPENAI_API_KEY`, `PYTHON_VERSION=3.12.8`, `CORS_ORIGINS=["https://<tu-frontend>"]`.
  Opcionales: `QUESTIONS_PER_IP_PER_DAY` (default 10 por IP cada 24 h) y `DAILY_QUESTION_LIMIT` (default 300 en total).

`--proxy-headers` hace que la app vea la IP real de cada visitante (Render está detrás de un proxy); sin eso, el rate limit trataría a todos los usuarios como uno solo.

## Frontend

