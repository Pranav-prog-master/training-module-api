from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.lesson import LessonCreate, LessonRead, LessonUpdate
from app.services.lesson_service import (
    create_lesson,
    delete_lesson,
    get_lesson_by_id,
    list_all_lessons,
    update_lesson,
)
from app.utils.response import success_response

router = APIRouter()


@router.get("/lessons")
def list_lessons(db: Session = Depends(get_db)) -> dict:
    lessons = list_all_lessons(db)
    return success_response(
        "Lessons retrieved successfully",
        [LessonRead.model_validate(lesson).model_dump(mode="json") for lesson in lessons],
    )


@router.get("/lessons/{lesson_id}")
def read_lesson(
    lesson_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    lesson = get_lesson_by_id(db, lesson_id)
    return success_response(
        "Lesson retrieved successfully",
        LessonRead.model_validate(lesson).model_dump(mode="json"),
    )


@router.post("/lessons", status_code=status.HTTP_201_CREATED)
def add_lesson(payload: LessonCreate, db: Session = Depends(get_db)) -> dict:
    lesson = create_lesson(db, payload)
    return success_response(
        "Lesson created successfully",
        LessonRead.model_validate(lesson).model_dump(mode="json"),
    )


@router.patch("/lessons/{lesson_id}")
def patch_lesson(
    payload: LessonUpdate,
    lesson_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    lesson = update_lesson(db, lesson_id, payload)
    return success_response(
        "Lesson updated successfully",
        LessonRead.model_validate(lesson).model_dump(mode="json"),
    )


@router.put("/lessons/{lesson_id}")
def replace_lesson(
    payload: LessonCreate,
    lesson_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    lesson = update_lesson(db, lesson_id, payload)
    return success_response(
        "Lesson updated successfully",
        LessonRead.model_validate(lesson).model_dump(mode="json"),
    )


@router.delete("/lessons/{lesson_id}")
def remove_lesson(
    lesson_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    deleted_id = delete_lesson(db, lesson_id)
    return success_response("Lesson deleted successfully", {"id": deleted_id})
