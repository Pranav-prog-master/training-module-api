# Presentation Outline — Training Module API

1. **Title and objective** — Backend Development Assessment BE-024; track
   training lesson completion independently for each mock user.
2. **Problem and scope** — Users, lessons, completion tracking; no authentication,
   frontend, or external integration.
3. **Architecture** — FastAPI routes, Pydantic schemas, completion service,
   SQLAlchemy models, SQLite persistence.
4. **Data model** — Users and lessons join through lesson completions; foreign
   keys and unique `(user_id, lesson_id)` constraint.
5. **API walkthrough** — Health, list users/lessons, create completion, list
   user completions, retrieve per-user lesson status; show Swagger UI.
6. **Reliability** — Request validation, normalized errors, transactions,
   idempotent duplicate requests, and database-enforced uniqueness.
7. **Testing and results** — Isolated pytest database, boundary/error cases,
   user independence, and restart persistence.
8. **Run and extend** — Environment setup, `uvicorn app.main:app`, `pytest`;
   possible next step is PostgreSQL configuration without changing domain logic.
