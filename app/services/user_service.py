from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import APIError
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


def list_all_users(db: Session) -> list[User]:
    """Return all users ordered by ID."""
    return list(db.scalars(select(User).order_by(User.id)))


def get_user_by_id(db: Session, user_id: int) -> User:
    """Fetch a single user or raise 404."""
    user = db.get(User, user_id)
    if user is None:
        raise APIError(404, "User not found", "USER_NOT_FOUND")
    return user


def create_user(db: Session, payload: UserCreate) -> User:
    """Create a user, rejecting duplicate username or email with 409."""
    existing = db.scalar(
        select(User).where(
            or_(User.username == payload.username, User.email == str(payload.email))
        )
    )
    if existing is not None:
        raise APIError(
            409,
            "A user with this username or email already exists",
            "USER_ALREADY_EXISTS",
        )

    user = User(username=payload.username, email=str(payload.email))
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError:
        db.rollback()
        raise APIError(
            409,
            "A user with this username or email already exists",
            "USER_ALREADY_EXISTS",
        )


def update_user(db: Session, user_id: int, payload: UserUpdate | UserCreate) -> User:
    """Update a user's username and/or email."""
    user = get_user_by_id(db, user_id)

    if payload.username is not None:
        conflict = db.scalar(
            select(User).where(User.username == payload.username, User.id != user_id)
        )
        if conflict is not None:
            raise APIError(
                409,
                "A user with this username already exists",
                "USER_ALREADY_EXISTS",
            )
        user.username = payload.username

    if payload.email is not None:
        email_str = str(payload.email)
        conflict = db.scalar(
            select(User).where(User.email == email_str, User.id != user_id)
        )
        if conflict is not None:
            raise APIError(
                409,
                "A user with this email already exists",
                "USER_ALREADY_EXISTS",
            )
        user.email = email_str

    try:
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError:
        db.rollback()
        raise APIError(
            409,
            "A user with this username or email already exists",
            "USER_ALREADY_EXISTS",
        )


def delete_user(db: Session, user_id: int) -> int:
    """Delete a user (and cascaded completions) by ID."""
    user = get_user_by_id(db, user_id)
    db.delete(user)
    db.commit()
    return user_id
