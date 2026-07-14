# CCH-BE (Contract Checker Backend)

A Django REST Framework (DRF) backend for the Contract Checker project, configured to run asynchronous APIs via an ASGI server. The project follows a clean, CQRS-style architecture where features live in separate apps, business logic is isolated from HTTP handling, and services are written functionally.

## Tech Stack

- **Python** >= 3.12 (managed with [`uv`](https://docs.astral.sh/uv/))
- **Django** + **Django REST Framework**
- **PostgreSQL** 16 (via `psycopg2`)
- **drf-spectacular** for OpenAPI / Swagger documentation
- **ASGI** server: `uvicorn` in development, `gunicorn` + `UvicornWorker` in production
- **Docker** / **Docker Compose** for containerized setup

## Architecture

```
apps/        Feature modules (checker, validation, dummy_feature)
config/      Django project settings, ASGI/WSGI entrypoints, URL routing
shared/      Reusable utilities and services
```

Each feature app follows a Command-Query-Separation structure:

- `views.py` – HTTP request/response handling with serializers
- `services.py` – business logic (create, update, delete)
- `selectors.py` – read/fetch operations from the database
- `types.py` – type definitions and type hints

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose (recommended)
- OR [uv](https://docs.astral.sh/uv/) and a local PostgreSQL instance for a native setup

## Environment Variables

The project is configured with `django-environ` and reads from a `.env` file. Copy the example below into a `.env` file at the project root:

```env
SECRET_KEY=change-me-to-a-long-random-string
DEBUG=True
DEPLOY_ENV=local
ALLOWED_HOSTS=*

DB_HOST=db
DB_PORT=5432
DB_NAME=drf_db
DB_USER=postgres
DB_PASSWORD=postgres
```

> `SECRET_KEY` is required (no default). The database values above match the defaults used by `docker-compose.yml`.

## Setup & Run (Docker — recommended)

1. Create the `.env` file as described above.
2. Build and start the services (web app + Postgres):

   ```bash
   docker compose up --build
   ```

   On first start the `entrypoint.sh` script automatically runs migrations and collects static files before launching the app.

3. The API will be available at:

   - API root: <http://localhost:8000>
   - Health check: <http://localhost:8000/api/health/>
   - Swagger UI: <http://localhost:8000/api-docs/>
   - OpenAPI schema: <http://localhost:8000/api/schema/>
   - Django admin: <http://localhost:8000/admin/>

To run in the background:

```bash
docker compose up -d --build
```

To stop and remove the containers:

```bash
docker compose down
```

## Setup & Run (Local / native with uv)

1. Create a `.env` file as described above (set `DB_HOST=localhost`).
2. Install dependencies into a virtual environment:

   ```bash
   uv sync
   ```

3. Start a local PostgreSQL instance and ensure the database defined in `.env` exists.
4. Apply migrations:

   ```bash
   uv run python manage.py migrate
   ```

5. Run the development server:

   ```bash
   uv run python manage.py runserver
   ```

## Production

Use the production compose file, which builds the optimized image and serves it with `gunicorn` using Uvicorn workers:

```bash
docker compose -f docker-compose.prod.yml up --build
```

The production `Dockerfile` uses a multi-stage build, excludes dev dependencies, runs as a non-root user, and exposes the health check on `/api/health/`.

## Useful Commands

```bash
# Apply database migrations
docker compose exec web python manage.py migrate

# Create a new migration after model changes
docker compose exec web python manage.py makemigrations

# Collect static files
docker compose exec web python manage.py collectstatic --noinput

# Open a Django shell
docker compose exec web python manage.py shell
```
