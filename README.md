# RAG SITE

Proyecto que aplica Generación Aumentada por Recuperación (Retrieval-Augmented Generation), una técnica utilizada para mejorar las respuestas de los modelos de lenguaje grandes utilizando información específica aportada por el desarrollador.

![Demo: el asistente responde una pregunta y una pregunta de seguimiento, mostrando las fuentes de cada respuesta](./assets/demo.gif)

## Backend

### Requisitos:

- Instalar python 3.10 o superior
- Crear entorno virtual con el siguiente comando:

```
cd [carpeta del proyecto]
python -m venv venv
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
uvicorn app:app --host 0.0.0.0 --port $PORT
```
- Variables de entorno: `OPENAI_API_KEY`, `PYTHON_VERSION=3.12.8`, `CORS_ORIGINS=["https://<tu-frontend>"]` y **`TRUSTED_PROXY_HOPS=1`**.
  Opcionales: `QUESTIONS_PER_IP_PER_DAY` (default 10 por IP cada 24 h) y `DAILY_QUESTION_LIMIT` (default 300 en total).

`TRUSTED_PROXY_HOPS=1` hace que el rate limit use la IP real de cada visitante: la que agrega el proxy de Render **al final** del header `X-Forwarded-For`. No usar `--forwarded-allow-ips="*"`: uvicorn tomaría el **primer** valor del header, que el cliente puede inventar para saltearse el límite.

## Frontend

### Instalar librerias

- Ejecutar el siguiente comando para instalar dependencias

```
npm i
```

- Para levantar el frontend con el siguiente comando

```
npm run start
```

- URL del backend: por defecto `http://127.0.0.1:8000`. En producción, definir la variable `REACT_APP_API_URL` (por ejemplo, en Vercel) con la URL del backend en Render.
