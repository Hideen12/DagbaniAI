# Dagbani AI - Backend (FastAPI)
# Use Python 3.12 for compatibility with dependencies
FROM python:3.12-slim

WORKDIR /app

# Install runtime deps (no heavy ML in slim image)
COPY requirements-docker.txt requirements-docker.txt
RUN pip install --no-cache-dir -r requirements-docker.txt

# Application
COPY app ./app
COPY scripts ./scripts
COPY run.py .

# Persisted data lives in /app/data (mounted volume)
ENV PYTHONUNBUFFERED=1
ENV DATABASE_URL=sqlite:////app/data/dagbani_ai.db
ENV UPLOAD_DIR=/app/data/uploads
ENV AUDIO_DIR=/app/data/uploads/audio

RUN chmod +x scripts/docker-entrypoint.sh 2>/dev/null || true

EXPOSE 8000

ENTRYPOINT ["/bin/sh", "-c", "mkdir -p /app/data/uploads/audio && python scripts/init_db.py 2>/dev/null || true && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
