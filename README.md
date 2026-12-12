# Training Module API

A standalone REST API for managing mock users and training lessons, with
completion records tracked independently for each user. Built for Backend
Development Assessment BE-024.

## Features

- FastAPI endpoints with generated Swagger/OpenAPI documentation.
- SQLAlchemy 2.x persistence on SQLite, without an external database server.
- Seeded mock users and lessons on startup for immediate testing.
- Per-user completion tracking, idempotent repeated completion requests, and a
  database-enforced uniqueness constraint.
- Pydantic v2 request validation (`422`), duplicate conflict handling (`409`),
  and consistent success/error envelopes.
- Isolated pytest API tests, including persistence across app restarts.

## Technology

Python 3.12+, FastAPI, SQLAlchemy 2.x, Pydantic v2, SQLite, pytest, and HTTPX.
Configuration uses environment variables and a local `.env` file.

## Architecture and project structure

Routes handle HTTP requests, schemas validate/serialize API data, models define
database tables, and services (`user_service`, `lesson_service`,
`completion_service`) implement the business logic and database queries.
The database session is injected per request via `get_db`.

```text
training-module-api/
├── app/
│   ├── core/          # Settings and API exceptions
│   ├── database/      # Engine, declarative base, session dependency
│   ├── models/        # SQLAlchemy entities (User, Lesson, LessonCompletion)
│   ├── schemas/       # Pydantic request/response types
│   ├── routes/        # Versioned API endpoints (health, users, lessons, completions)
│   ├── services/      # User, lesson, and completion business logic
│   ├── utils/         # Shared response helpers
│   └── main.py        # Application factory, lifespan, and error handlers
├── tests/             # API and persistence tests
├── docs/              # API and implementation documentation
├── postman/           # Importable Postman collection with demo CRUD requests
├── .env.example
├── requirements.txt
└── pytest.ini
```

## Database schema

- **users**: `id`, unique `username`, unique `email`, `created_at`.
- **lessons**: `id`, unique `title`, `description`, `created_at`.
- **lesson_completions**: `id`, foreign keys `user_id` and `lesson_id`,
  `completed_at`; unique pair `(user_id, lesson_id)`.

The completion table links each mock user to their completed lessons. SQLite
data is stored in `training_module.db` by default and survives application
restarts. The schema uses standard SQLAlchemy constructs and can be configured
for PostgreSQL by providing a PostgreSQL SQLAlchemy URL and driver.

## Installation

From the `training-module-api` directory, create and activate a virtual
environment, then install dependencies:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run the application

```powershell
uvicorn app.main:app --reload
```

The API is served at `http://127.0.0.1:8000`. Swagger UI is at
`http://127.0.0.1:8000/docs`; ReDoc is at `/redoc`. Startup creates tables and
adds three mock users (`alex`, `jordan`, `sam`) and three lessons if missing.

## API endpoints and detailed URLs

Base path: `/api/v1`

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/users` | List seeded users |
| GET | `/lessons` | List training lessons |
| POST | `/completions` | Complete a lesson for a user |
| GET | `/users/{user_id}/completions` | List completions for one user |
| GET | `/users/{user_id}/lessons/{lesson_id}` | Check completion status |

Completion request:

```http
POST /api/v1/completions
Content-Type: application/json
```

```json
{"user_id": 1, "lesson_id": 1}
```

Success response:

```json
{
  "success": true,
  "message": "Lesson completed successfully",
  "data": {
    "id": 1,
    "user_id": 1,
    "lesson_id": 1,
    "completed_at": "2026-01-01T12:00:00"
  }
}
```

Repeating the request returns the same record and an "already completed"
message, without creating another row. Errors share the following shape:

```json
{
  "success": false,
  "message": "User not found",
  "error": {"code": "USER_NOT_FOUND"}
}
```

Missing/invalid IDs return `422`; unknown users or lessons return `404`.
See [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) for all response
details and [the Postman collection](postman/Training-Module-API.postman_collection.json)
for ready-to-run requests.

## Tests

Tests use an in-memory SQLite database (and a temporary isolated file only for
the persistence test), so they do not modify development data:

```powershell
pytest
```

Coverage includes health, seeded users and lessons, valid and invalid
completion requests, missing fields, ID boundaries, idempotency, independent
user records, completion listing/status, and persistence after app recreation.

## GitHub submission

1. Create a GitHub repository for the project.
2. From this folder, run `git init` if needed, then `git add .`.
3. Review `git status` and confirm `.env`, database files, virtual environments,
   and caches are ignored.
4. Commit and push using the repository's normal workflow.
5. Include the README, docs, tests, and Postman collection; do not commit local
   `.env` values or generated database files.

Presentation guidance is in [docs/PRESENTATION_OUTLINE.md](docs/PRESENTATION_OUTLINE.md).
Additional design choices are in [docs/IMPLEMENTATION_NOTES.md](docs/IMPLEMENTATION_NOTES.md).
