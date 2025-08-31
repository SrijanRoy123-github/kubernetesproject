# Dockerfile
FROM python:3.11-slim AS runtime

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

# Optional but handy: curl for troubleshooting health endpoints
RUN apt-get update -y && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# App code
COPY src/ ./src/

# Security: run as non-root
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8080

# You can also define a container-level healthcheck (K8s probes exist too)
# HEALTHCHECK --interval=30s --timeout=3s CMD curl -f http://127.0.0.1:8080/healthz || exit 1

CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:8080", "src.wsgi:app"]
