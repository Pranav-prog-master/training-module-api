# Presentation Outline — Training Module API

Aligned with `Training_Module_API_Backend_Developer_Presentation_Ready.pptx`
(11 slides, Backend Development Assessment BE-024).

1. **Slide 1 — Project Overview (`01 / 11`)**
   - **Title:** Training Module API (Backend Development Assessment BE-024).
   - **Objective:** Build a standalone REST API that records which training
     lessons each mock user has completed, keeps progress isolated per user,
     persists records in a database, and validates requests with consistent
     responses.
   - **Core theory:** Expose resources over standard HTTP methods, validate
     inputs, apply business rules, and store/retrieve state from the database.

2. **Slide 2 — Problem Statement (`02 / 11`)**
   - **Problem:** A training platform needs a reliable way to track which
     lessons each learner has completed.
   - **Key requirements:**
     - Link each completion to both a user and a lesson.
     - Keep one user's progress isolated from other users.
     - Reject invalid user or lesson references (`404`) and invalid payloads (`422`).
     - Prevent duplicate records on repeated requests.
     - Persist completion records with timestamps across restarts.
   - **Flow:** Input (`user_id` + `lesson_id`) -> Process (validate and record
     completion) -> Output (user-specific progress).

3. **Slide 3 — Technology Stack (`03 / 11`)**
   - **Core stack:** Python 3.12+, FastAPI (REST endpoints + OpenAPI/Swagger),
     SQLite (standalone relational storage), SQLAlchemy 2.x (ORM), Pydantic v2
     (validation & serialization), and `pytest` + `HTTPX` (automated API tests).
   - **Supporting tools:** Postman (`postman/Training-Module-API.postman_collection.json`)
     for manual checks, plus Git and GitHub for version control.

4. **Slide 4 — Architecture (`04 / 11`)**
   - **Layered backend architecture:**
     1. **Routes** (`app/routes/`): Receive HTTP requests, validate path/body
        inputs, and return the standard response envelope.
     2. **Schemas** (`app/schemas/`): Pydantic v2 models for request validation
        and response serialization.
     3. **Services** (`app/services/`): Encapsulate business rules, uniqueness
        checks, and database transactions (`user_service`, `lesson_service`,
        `completion_service`).
     4. **Database** (`app/models/`, `app/database/`): SQLAlchemy 2.x ORM models
        and request-scoped sessions injected via `get_db`.

5. **Slide 5 — Database Design (`05 / 11`)**
   - **Relational data model:**
     - `users`: `id` (PK), `username` (unique), `email` (unique), `created_at`.
     - `lessons`: `id` (PK), `title` (unique), `description`, `created_at`.
     - `lesson_completions`: `id` (PK), `user_id` (FK), `lesson_id` (FK),
       `completed_at`.
   - **Integrity rule:** `UNIQUE(user_id, lesson_id)` (`uq_user_lesson_completion`)
     ensures at most one completion record per user per lesson, with `CASCADE`
     deletes from parent tables.

6. **Slide 6 — API Contract (`06 / 11`)**
   - **Version prefix & docs:** `/api/v1` with interactive Swagger UI at `/docs`.
   - **Core assessment endpoints:**
     - `GET /api/v1/health` — Check service status.
     - `GET /api/v1/users` — List mock users.
     - `GET /api/v1/lessons` — List training lessons.
     - `POST /api/v1/completions` — Mark a lesson completed (`201` created,
       `200` if already completed).
     - `GET /api/v1/users/{user_id}/completions` — View user progress.
     - `GET /api/v1/users/{user_id}/lessons/{lesson_id}` — View one lesson status.
   - **Extended project CRUD endpoints:** `GET/{id}`, `POST`, `PATCH`, `PUT`, and
     `DELETE` for `/api/v1/users` and `/api/v1/lessons`, plus `DELETE` for
     `/api/v1/completions/{completion_id}` and
     `/api/v1/users/{user_id}/lessons/{lesson_id}`.

7. **Slide 7 — Business Rules (`07 / 11`)**
   - **Completion request lifecycle:**
     - Verify both `user_id` and `lesson_id` exist (`404` otherwise).
     - Check whether `(user_id, lesson_id)` already exists before inserting.
     - If already completed, return the existing record (`200`); otherwise save a
       timestamped completion (`201`).
     - Rely on `uq_user_lesson_completion` plus `IntegrityError` rollback and
       re-fetch to handle concurrent duplicate requests safely (idempotency).

8. **Slide 8 — Manual API Testing (`08 / 11`)**
   - **Postman demo:** Walk through `POST /api/v1/completions` with
     `{"user_id": 1, "lesson_id": 2}` and verify `201 Created`, completion `id`,
     and `completed_at` timestamp (followed by a repeat request returning `200`).
   - Also demonstrate full CRUD requests from
     `postman/Training-Module-API.postman_collection.json`.

9. **Slide 9 — Automated Testing (`09 / 11`)**
   - **Pytest validation plan (`pytest -v`):**
     - **Positive:** Valid user and lesson create a completion (`201`), plus full
       user/lesson CRUD lifecycles.
     - **Negative:** Unknown user/lesson (`404`), duplicate conflicts (`409`),
       and missing/invalid fields or non-positive IDs (`422`).
     - **Business rules:** Duplicate completions do not add rows; different
       users remain independent; deletions remove records cleanly.
     - **Persistence:** Temporary-file test confirms completion records remain
       after recreating the application.

10. **Slide 10 — Conclusion (`10 / 11`)**
    - **Project outcome:** Delivers a clean, maintainable REST API for per-user
      lesson completion tracking with relational integrity, database-enforced
      duplicate protection, OpenAPI documentation, Postman collection, automated
      tests, and Vercel deployment config (`vercel.json`).
    - **Next steps:** Run `pytest -v`, capture live API/Postman screenshots for
      Slide 8, and configure PostgreSQL `DATABASE_URL` when deploying to cloud
      serverless environments.

11. **Slide 11 — Closing (`11 / 11`)**
    - Questions & Discussion (`Training Module API • Backend Development • Assessment BE-024`).
