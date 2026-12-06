# syntax=docker/dockerfile:1
# Imagen del servicio asistente. Versiones fijadas (§4.6).
#   runtime (por defecto): la que se despliega.
#   test: añade ruff y pytest; la usa `make test`.

FROM ghcr.io/astral-sh/uv:0.13.13 AS uv

FROM python:3.12.16-slim AS base
COPY --from=uv /uv /usr/local/bin/uv
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

FROM base AS test
RUN uv sync --frozen
COPY . .
CMD ["sh", "-c", "ruff check . && ruff format --check . && pytest"]

FROM base AS runtime
COPY alembic.ini start.sh ./
COPY alembic ./alembic
COPY app ./app
RUN useradd --system --uid 10001 --no-create-home telfrap
USER telfrap
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '8000') + '/health', timeout=4)"]
CMD ["./start.sh"]
