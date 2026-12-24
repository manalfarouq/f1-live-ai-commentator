FROM python:3.11-slim

# libgomp1 : LightGBM ; les autres : OpenCV, EasyOCR et YOLO
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 libgl1 libglib2.0-0 libxcb1 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv==0.8.17

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project --no-cache
ENV PATH="/app/.venv/bin:$PATH"

COPY backend/app ./app
COPY models ./models

# Dossiers où l'API écrit : règlement indexé et modèles téléchargés (EasyOCR, embeddings)
RUN useradd --create-home api && mkdir -p data && chown api data
USER api

EXPOSE 8000
HEALTHCHECK --start-period=120s CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://localhost:8000/health', timeout=3)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
