# syntax=docker/dockerfile:1.7
##############################
# ---- Base build stage ---- #
##############################
FROM python:3.12-slim AS builder

# Pull the uv binary from Astral's official image (no need to pip-install uv itself)
COPY --from=ghcr.io/astral-sh/uv:0.7.13 /uv /uvx /usr/local/bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
  PYTHONUNBUFFERED=1 \
  UV_NO_CACHE=1 \
  UV_PYTHON_DOWNLOADS=never \
  UV_LINK_MODE=copy \
  UV_PROJECT_ENVIRONMENT=/opt/venv

WORKDIR /app

# System deps needed only to BUILD python packages (e.g. psycopg2, Pillow)
RUN apt-get update && apt-get install -y --no-install-recommends \
  build-essential \
  libpq-dev \
  gcc \
  && rm -rf /var/lib/apt/lists/*

# Copy only dependency manifests first so this layer is cached
# unless pyproject.toml / uv.lock actually change
COPY pyproject.toml uv.lock ./

# --frozen: fail if uv.lock is out of date instead of silently re-resolving
# --no-dev: skip dev/test dependency groups in the production image
# --no-install-project: install deps only (project source isn't copied in yet)
RUN uv sync --frozen --no-dev --no-install-project

# Now copy the rest of the source and install the project itself
# (separated so app-code changes don't bust the dependency-install cache layer)
COPY . .
RUN uv sync --frozen --no-dev


##############################
# ---- Final runtime stage --#
##############################
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
  PYTHONUNBUFFERED=1 \
  PATH="/opt/venv/bin:$PATH" \
  DJANGO_SETTINGS_MODULE=config.settings \
  PORT=8000

WORKDIR /app

# Only runtime system deps (no compilers) — keeps image small & attack surface low
RUN apt-get update && apt-get install -y --no-install-recommends \
  libpq5 \
  curl \
  && rm -rf /var/lib/apt/lists/* \
  && addgroup --system django \
  && adduser --system --ingroup django --no-create-home django

# Bring in the pre-built virtualenv from the builder stage (no build tools here)
COPY --from=builder /opt/venv /opt/venv

# Copy project source
COPY --chown=django:django . .

# Static/media dirs owned by the app user (mount volumes over these in prod if needed)
RUN mkdir -p /app/staticfiles /app/mediafiles \
  && chown -R django:django /app/staticfiles /app/mediafiles

COPY --chown=django:django entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

USER django
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:${PORT}/api/health/ || exit 1

ENTRYPOINT ["/entrypoint.sh"]

# Gunicorn as process manager, Uvicorn as the ASGI worker class.
# Tune --workers to (2 x CPU cores) + 1; adjust via env/CMD override if needed.
CMD ["python","manage.py","runserver"]
