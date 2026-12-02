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

## Frontend

