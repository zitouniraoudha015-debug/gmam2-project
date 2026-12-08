FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim-bookworm AS application
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/wattan-matplotlib
WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/wattan-requirements.txt
# The default diagnostic pipeline uses hashing. Qwen diagnostics are optional.
ARG INSTALL_M2_QWEN=false
RUN if [ "$INSTALL_M2_QWEN" = "true" ]; then \
        pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu 'torch>=2.2' \
        && pip install --no-cache-dir -r /tmp/wattan-requirements.txt; \
    else \
        sed -E '/^(torch|sentence-transformers)[[:space:]<=>~!;]/d' /tmp/wattan-requirements.txt > /tmp/wattan-runtime-requirements.txt \
        && pip install --no-cache-dir -r /tmp/wattan-runtime-requirements.txt; \
    fi

COPY backend/ ./backend/
COPY models/ ./models/
COPY frontend/src/assets/wattan-logo.webp ./frontend/src/assets/wattan-logo.webp
COPY --from=frontend /build/dist ./frontend/dist

RUN useradd --create-home --uid 1000 wattan \
    && mkdir -p /app/data /app/artifacts \
    && chown wattan:wattan /app/data /app/artifacts
USER wattan

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=4s --start-period=45s \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/healthz', timeout=3).close()"]
CMD ["python", "-m", "uvicorn", "backend.app.container:app", "--host", "0.0.0.0", "--port", "8000"]
