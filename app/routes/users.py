from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.services.user_service import (
    create_user,
    delete_user,
    get_user_by_id,
    list_all_users,
    update_user,
)
from app.utils.response import success_response

router = APIRouter()


@router.get("/users")
def list_users(db: Session = Depends(get_db)) -> dict:
    users = list_all_users(db)
    return success_response(
        "Users retrieved successfully",
        [UserRead.model_validate(user).model_dump(mode="json") for user in users],
    )


@router.get("/users/{user_id}")
def read_user(
    user_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    user = get_user_by_id(db, user_id)
    return success_response(
        "User retrieved successfully",
        UserRead.model_validate(user).model_dump(mode="json"),
    )


@router.post("/users", status_code=status.HTTP_201_CREATED)
def add_user(payload: UserCreate, db: Session = Depends(get_db)) -> dict:
    user = create_user(db, payload)
    return success_response(
        "User created successfully",
        UserRead.model_validate(user).model_dump(mode="json"),
    )


@router.patch("/users/{user_id}")
def patch_user(
    payload: UserUpdate,
    user_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    user = update_user(db, user_id, payload)
    return success_response(
        "User updated successfully",
        UserRead.model_validate(user).model_dump(mode="json"),
    )


@router.put("/users/{user_id}")
def replace_user(
    payload: UserCreate,
    user_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    user = update_user(db, user_id, payload)
    return success_response(
        "User updated successfully",
        UserRead.model_validate(user).model_dump(mode="json"),
    )


@router.delete("/users/{user_id}")
def remove_user(
    user_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> dict:
    deleted_id = delete_user(db, user_id)
    return success_response("User deleted successfully", {"id": deleted_id})
