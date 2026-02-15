#!/bin/sh
set -e
mkdir -p /app/data/uploads/audio
export DATABASE_URL="${DATABASE_URL:-sqlite:////app/data/dagbani_ai.db}"
export UPLOAD_DIR="${UPLOAD_DIR:-/app/data/uploads}"
export AUDIO_DIR="${AUDIO_DIR:-/app/data/uploads/audio}"
cd /app
python scripts/init_db.py 2>/dev/null || true
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
