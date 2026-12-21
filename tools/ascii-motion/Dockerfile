FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY tools/ascii-motion/ /app/tools/ascii-motion/
RUN python -m pip install --upgrade pip \
    && python -m pip install -r /app/tools/ascii-motion/requirements.txt \
    && python -m pip install -r /app/tools/ascii-motion/web/requirements.txt

WORKDIR /app/tools/ascii-motion/web
EXPOSE 8000
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 110 app:app"]
