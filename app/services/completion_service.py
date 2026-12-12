from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import APIError
from app.models.completion import LessonCompletion
from app.models.lesson import Lesson
from app.models.user import User
from app.schemas.completion import CompletionCreate


def complete_lesson(db: Session, request: CompletionCreate) -> tuple[LessonCompletion, bool]:
    user = db.get(User, request.user_id)
    if user is None:
        raise APIError(404, "User not found", "USER_NOT_FOUND")

    lesson = db.get(Lesson, request.lesson_id)
    if lesson is None:
        raise APIError(404, "Lesson not found", "LESSON_NOT_FOUND")

    existing = db.scalar(
        select(LessonCompletion).where(
            LessonCompletion.user_id == request.user_id,
            LessonCompletion.lesson_id == request.lesson_id,
        )
    )
    if existing is not None:
        return existing, False

    completion = LessonCompletion(user_id=request.user_id, lesson_id=request.lesson_id)
    try:
        db.add(completion)
        db.commit()
        db.refresh(completion)
        return completion, True
    except IntegrityError:
        db.rollback()
        existing = db.scalar(
            select(LessonCompletion).where(
                LessonCompletion.user_id == request.user_id,
                LessonCompletion.lesson_id == request.lesson_id,
            )
        )
        if existing is not None:
            return existing, False
        raise


def get_user_completions(db: Session, user_id: int) -> list[LessonCompletion]:
    if db.get(User, user_id) is None:
        raise APIError(404, "User not found", "USER_NOT_FOUND")
    return list(
        db.scalars(
            select(LessonCompletion)
            .where(LessonCompletion.user_id == user_id)
            .order_by(LessonCompletion.completed_at, LessonCompletion.id)
        )
    )


def get_lesson_status(
    db: Session, user_id: int, lesson_id: int
) -> LessonCompletion | None:
    if db.get(User, user_id) is None:
        raise APIError(404, "User not found", "USER_NOT_FOUND")
    if db.get(Lesson, lesson_id) is None:
        raise APIError(404, "Lesson not found", "LESSON_NOT_FOUND")
    return db.scalar(
        select(LessonCompletion).where(
            LessonCompletion.user_id == user_id,
            LessonCompletion.lesson_id == lesson_id,
        )
    )


def delete_completion(db: Session, completion_id: int) -> int:
    """Delete a completion record by its primary key."""
    completion = db.get(LessonCompletion, completion_id)
    if completion is None:
        raise APIError(404, "Completion not found", "COMPLETION_NOT_FOUND")
    db.delete(completion)
    db.commit()
    return completion_id


def delete_user_lesson_completion(db: Session, user_id: int, lesson_id: int) -> int:
    """Delete a completion record for a specific user and lesson."""
    completion = get_lesson_status(db, user_id, lesson_id)
    if completion is None:
        raise APIError(404, "Completion not found", "COMPLETION_NOT_FOUND")
    completion_id = completion.id
    db.delete(completion)
    db.commit()
    return completion_id
