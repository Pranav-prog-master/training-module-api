from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import APIError
from app.models.lesson import Lesson
from app.schemas.lesson import LessonCreate, LessonUpdate


def list_all_lessons(db: Session) -> list[Lesson]:
    """Return all lessons ordered by ID."""
    return list(db.scalars(select(Lesson).order_by(Lesson.id)))


def get_lesson_by_id(db: Session, lesson_id: int) -> Lesson:
    """Fetch a single lesson or raise 404."""
    lesson = db.get(Lesson, lesson_id)
    if lesson is None:
        raise APIError(404, "Lesson not found", "LESSON_NOT_FOUND")
    return lesson


def create_lesson(db: Session, payload: LessonCreate) -> Lesson:
    """Create a lesson, rejecting duplicate titles with 409."""
    existing = db.scalar(select(Lesson).where(Lesson.title == payload.title))
    if existing is not None:
        raise APIError(
            409,
            "A lesson with this title already exists",
            "LESSON_ALREADY_EXISTS",
        )

    lesson = Lesson(title=payload.title, description=payload.description)
    try:
        db.add(lesson)
        db.commit()
        db.refresh(lesson)
        return lesson
    except IntegrityError:
        db.rollback()
        raise APIError(
            409,
            "A lesson with this title already exists",
            "LESSON_ALREADY_EXISTS",
        )


def update_lesson(
    db: Session, lesson_id: int, payload: LessonUpdate | LessonCreate
) -> Lesson:
    """Update a lesson's title and/or description."""
    lesson = get_lesson_by_id(db, lesson_id)

    if payload.title is not None:
        conflict = db.scalar(
            select(Lesson).where(Lesson.title == payload.title, Lesson.id != lesson_id)
        )
        if conflict is not None:
            raise APIError(
                409,
                "A lesson with this title already exists",
                "LESSON_ALREADY_EXISTS",
            )
        lesson.title = payload.title

    if payload.description is not None:
        lesson.description = payload.description

    try:
        db.commit()
        db.refresh(lesson)
        return lesson
    except IntegrityError:
        db.rollback()
        raise APIError(
            409,
            "A lesson with this title already exists",
            "LESSON_ALREADY_EXISTS",
        )


def delete_lesson(db: Session, lesson_id: int) -> int:
    """Delete a lesson (and cascaded completions) by ID."""
    lesson = get_lesson_by_id(db, lesson_id)
    db.delete(lesson)
    db.commit()
    return lesson_id
