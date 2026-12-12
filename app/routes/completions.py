from fastapi import APIRouter, Depends, Path, Response, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.completion import (
    CompletionCreate,
    CompletionRead,
    LessonCompletionStatus,
)
from app.services.completion_service import (
    complete_lesson,
    delete_completion,
    delete_user_lesson_completion,
    get_lesson_status,
    get_user_completions,
)
from app.utils.response import success_response

router = APIRouter()


@router.post("/completions", status_code=status.HTTP_201_CREATED)
def create_completion(
    payload: CompletionCreate,
    response: Response,
    db: Session = Depends(get_db),
) -> dict:
    completion, created = complete_lesson(db, payload)
    response.status_code = (
        status.HTTP_201_CREATED if created else status.HTTP_200_OK
    )
    message = (
        "Lesson completed successfully"
        if created
        else "Lesson was already completed"
    )
    return success_response(
        message,
        CompletionRead.model_validate(completion).model_dump(mode="json"),
    )


@router.get("/users/{user_id}/completions")
def list_user_completions(
    user_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> dict:
    completions = get_user_completions(db, user_id)
    data = [
        CompletionRead.model_validate(item).model_dump(mode="json")
        for item in completions
    ]
    return success_response("User completions retrieved successfully", data)


@router.get("/users/{user_id}/lessons/{lesson_id}")
def read_lesson_status(
    user_id: int = Path(gt=0),
    lesson_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    completion = get_lesson_status(db, user_id, lesson_id)
    data = LessonCompletionStatus(
        user_id=user_id,
        lesson_id=lesson_id,
        completed=completion is not None,
        completion=completion,
    )
    return success_response(
        "Lesson completion status retrieved successfully",
        data.model_dump(mode="json"),
    )


@router.delete("/completions/{completion_id}")
def remove_completion(
    completion_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    deleted_id = delete_completion(db, completion_id)
    return success_response("Completion deleted successfully", {"id": deleted_id})


@router.delete("/users/{user_id}/lessons/{lesson_id}")
def remove_user_lesson_completion(
    user_id: int = Path(gt=0),
    lesson_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    deleted_id = delete_user_lesson_completion(db, user_id, lesson_id)
    return success_response("Completion deleted successfully", {"id": deleted_id})
