# Implementation Notes

## Technical approach

The API is a standalone FastAPI application built with an application-factory
pattern (`create_app` in `app/main.py`). Route modules handle HTTP routing and
status codes, Pydantic v2 schemas validate inputs and serialize outputs,
SQLAlchemy 2.x models define the relational schema, and dedicated service
modules (`user_service`, `lesson_service`, `completion_service`) encapsulate
business rules and transaction management.

An async `lifespan` context manager creates missing database tables on startup
(`Base.metadata.create_all`), seeds initial demo records via
`seed_mock_data`, and disposes the SQLAlchemy engine cleanly on shutdown.
Database sessions are injected per request with `get_db` and automatically
closed in a `finally` block after each request completes.

## Architecture

- `app/core/config.py`: `pydantic-settings` `Settings` class (`app_name`,
  `debug`, `database_url`) backed by environment variables and `.env`, cached
  with `@lru_cache` via `get_settings()`.
- `app/core/exceptions.py`: Custom `APIError` exception carrying `status_code`,
  `message`, `code`, and optional `details`.
- `app/database/base.py`: SQLAlchemy `DeclarativeBase` (`Base`).
- `app/database/connection.py`: Engine creation (`create_database_engine`),
  session factory (`create_session_factory` with `autoflush=False` and
  `expire_on_commit=False`), and `get_db` request dependency.
- `app/models/`:
  - `User` (`users` table): `id`, `username`, `email`, `created_at`, and
    `completions` relationship.
  - `Lesson` (`lessons` table): `id`, `title`, `description`, `created_at`, and
    `completions` relationship.
  - `LessonCompletion` (`lesson_completions` table): `id`, `user_id`,
    `lesson_id`, `completed_at`, and `user`/`lesson` relationships.
- `app/schemas/`:
  - `user.py`: `UserCreate`, `UserUpdate`, and `UserRead`.
  - `lesson.py`: `LessonCreate`, `LessonUpdate`, and `LessonRead`.
  - `completion.py`: `CompletionCreate`, `CompletionRead`, and
    `LessonCompletionStatus`.
- `app/routes/`: Versioned routers mounted under `/api/v1` in `app/main.py`
  (`health`, `users`, `lessons`, `completions`).
- `app/services/`:
  - `user_service.py`: User listing, lookup, creation, partial/full updates,
    conflict checks, and deletion.
  - `lesson_service.py`: Lesson listing, lookup, creation, partial/full
    updates, conflict checks, and deletion.
  - `completion_service.py`: Idempotent lesson completion, per-user completion
    listing, single-lesson status checks, and deletion by completion ID or
    `(user_id, lesson_id)` pair.
- `app/utils/response.py`: `success_response` and `error_response` envelope
  helpers.
- `postman/Training-Module-API.postman_collection.json`: Pre-configured Postman
  collection with demo CRUD payloads for Users, Lessons, and Completions.
- `tests/`: Isolated pytest suite using an in-memory SQLite database plus a
  temporary-file persistence test.

## Database design

`users` and `lessons` are independent parent tables, and `lesson_completions`
models a many-to-many completion relationship between them:

- **`users`**: `username` (`String(50)`, unique, not null), `email`
  (`String(254)`, unique, not null), `created_at` (`DateTime(timezone=True)`,
  server default `func.now()`).
- **`lessons`**: `title` (`String(150)`, unique, not null), `description`
  (`Text`, not null), `created_at` (`DateTime(timezone=True)`, server default
  `func.now()`).
- **`lesson_completions`**:
  - Foreign keys `user_id -> users.id` and `lesson_id -> lessons.id`, both
    indexed and configured with `ondelete="CASCADE"`.
  - Named unique constraint `uq_user_lesson_completion` on
    `(user_id, lesson_id)` to prevent duplicate completion records at the
    database layer.
  - ORM relationships on `User` and `Lesson` configure
    `cascade="all, delete-orphan"`, so deleting a user or lesson removes its
    associated completion records cleanly.

For SQLite URLs, `create_database_engine` sets `check_same_thread=False` so
FastAPI request threads can share connections safely, and uses SQLAlchemy's
`StaticPool` for `sqlite://` / `sqlite:///:memory:` so in-memory test databases
persist across requests within a test. Non-SQLite URLs (such as PostgreSQL)
are supported by configuring `DATABASE_URL` and installing the target driver.

## CRUD design and endpoint behavior

- **Users (`/api/v1/users`)**: Supports listing (`GET /users`), single retrieval
  (`GET /users/{user_id}`), creation (`POST /users`, returns `201`), partial
  updates (`PATCH /users/{user_id}`), full replacement (`PUT /users/{user_id}`),
  and deletion (`DELETE /users/{user_id}`).
- **Lessons (`/api/v1/lessons`)**: Supports listing (`GET /lessons`), single
  retrieval (`GET /lessons/{lesson_id}`), creation (`POST /lessons`, returns
  `201`), partial updates (`PATCH /lessons/{lesson_id}`), full replacement
  (`PUT /lessons/{lesson_id}`), and deletion (`DELETE /lessons/{lesson_id}`).
- **Completions**: Supports creating/marking completion (`POST /completions`),
  listing a user's completions (`GET /users/{user_id}/completions`), checking
  status (`GET /users/{user_id}/lessons/{lesson_id}`), and deleting a completion
  either by its primary key (`DELETE /completions/{completion_id}`) or by pair
  (`DELETE /users/{user_id}/lessons/{lesson_id}`).

Supporting both `PATCH` (optional fields via `*Update` schemas) and `PUT`
(all required fields via `*Create` schemas) prevents `405 Method Not Allowed`
errors regardless of which HTTP update method a client uses.

## Validation and error handling

- **Input validation**:
  - `UserCreate`/`UserUpdate` enforce whitespace-stripped non-empty `username`
    (`1..50` chars via `StringConstraints`) and valid `EmailStr` emails.
  - `LessonCreate`/`LessonUpdate` enforce whitespace-stripped non-empty `title`
    (`1..150` chars) and non-empty `description`.
  - Path IDs (`user_id`, `lesson_id`, `completion_id`) and `CompletionCreate`
    body IDs require integers `> 0` (`gt=0`).
- **Centralized exception handlers** (`app/main.py`):
  - `APIError`: Returns the configured status code (`404`, `409`, etc.) and
    structured `error.code` (`USER_NOT_FOUND`, `LESSON_NOT_FOUND`,
    `COMPLETION_NOT_FOUND`, `USER_ALREADY_EXISTS`, `LESSON_ALREADY_EXISTS`).
  - `RequestValidationError`: Returns `422` with `VALIDATION_ERROR` and a list
    of `{"field": ..., "message": ...}` entries.
  - `StarletteHTTPException`: Normalizes HTTP errors (`400`, `404`, `405`,
    `409`, etc.) into the standard error envelope (`HTTP_ERROR` for `405`
    Method Not Allowed, `NOT_FOUND` for `404`, etc.).
  - `SQLAlchemyError` and unhandled `Exception`: Logged server-side and
    returned as a generic `500` (`INTERNAL_ERROR`) without exposing SQL queries
    or stack traces.

## Duplicate prevention and transactions

- **Users and Lessons**: `user_service` and `lesson_service` check for existing
  duplicate `username`/`email` or `title` values before committing, and also
  catch `IntegrityError` on commit (rolling back the session and raising `409`
  conflict errors) to protect against concurrent requests.
- **Completions**: `completion_service.complete_lesson` verifies that both the
  user and lesson exist (`404` otherwise), checks for an existing
  `(user_id, lesson_id)` record, and inserts inside a transaction. If a
  concurrent insert triggers `IntegrityError` on `uq_user_lesson_completion`,
  the session rolls back and returns the existing completion with `200 OK`
  (`"Lesson was already completed"`), keeping `POST /api/v1/completions`
  idempotent.

## Seed data and persistence

On startup, `seed_mock_data` checks for three default users (`alex`, `jordan`,
`sam`) and three default lessons (`Workplace Safety`, `Data Privacy`,
`Security Awareness`) and inserts only missing entries. Existing rows and
completion records are preserved in `training_module.db` across server
restarts.

## Testing strategy

Run `pytest` from the project root (`tests/` is configured in `pytest.ini`):

- `tests/conftest.py` builds a fresh `FastAPI` instance per test with
  `Settings(database_url="sqlite:///:memory:")`, keeping the development
  `training_module.db` untouched.
- `tests/test_health.py` verifies root and health check responses.
- `tests/test_users.py` and `tests/test_lessons.py` cover seeded reads, full
  `POST` -> `GET` -> `PATCH` -> `PUT` -> `DELETE` lifecycles, `409` duplicate
  conflicts, `404` missing resources, and `422` path ID boundaries.
- `tests/test_completions.py` covers completion creation, `404`/`422` validation,
  idempotency, per-user isolation, deletion by ID and `(user_id, lesson_id)`,
  and `test_completion_persists_across_app_restarts` using a temporary SQLite
  file via `tmp_path`.
