# Training Module API

Base URL: `http://127.0.0.1:8000/api/v1`

Interactive OpenAPI documentation is available at `/docs`; the machine-readable
schema is at `/openapi.json`.

All responses use an envelope:

```json
{"success": true, "message": "Users retrieved successfully", "data": []}
```

Errors use:

```json
{
  "success": false,
  "message": "User not found",
  "error": {"code": "USER_NOT_FOUND"}
}
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Health check |
| GET | `/api/v1/users` | List seeded mock users |
| GET | `/api/v1/lessons` | List training lessons |
| POST | `/api/v1/completions` | Mark a lesson complete for a user |
| GET | `/api/v1/users/{user_id}/completions` | List a user's completions |
| GET | `/api/v1/users/{user_id}/lessons/{lesson_id}` | Get a user's completion status |

### Mark a lesson complete

Request:

```http
POST /api/v1/completions
Content-Type: application/json
```

```json
{"user_id": 1, "lesson_id": 2}
```

New completion response (`201 Created`):

```json
{
  "success": true,
  "message": "Lesson completed successfully",
  "data": {
    "id": 1,
    "user_id": 1,
    "lesson_id": 2,
    "completed_at": "2026-01-01T12:00:00"
  }
}
```

Repeated requests return the same completion with
`"message": "Lesson was already completed"` and `200 OK`; no additional row is
created.
Unknown users and lessons return `404` (`USER_NOT_FOUND` and
`LESSON_NOT_FOUND`). Missing, malformed, zero, or negative identifiers return
`422` (`VALIDATION_ERROR`).

### List completions

`GET /api/v1/users/1/completions` returns an array in `data`. A valid user with
no completions receives an empty array. An unknown user returns `404`.

### Completion status

`GET /api/v1/users/1/lessons/2` returns:

```json
{
  "success": true,
  "message": "Lesson completion status retrieved successfully",
  "data": {
    "user_id": 1,
    "lesson_id": 2,
    "completed": false,
    "completion": null
  }
}
```

## Status codes

`200` successful reads, `201` completion request accepted, `404` missing user
or lesson, `422` invalid request, and `500` unexpected server/database failure.
Internal exception details are not returned to clients.

The Postman collection is in `postman/Training-Module-API.postman_collection.json`.
