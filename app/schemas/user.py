from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints

UsernameStr = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)
]


class UserCreate(BaseModel):
    """Payload to create a new user."""

    username: UsernameStr
    email: EmailStr


class UserUpdate(BaseModel):
    """Payload to partially update an existing user."""

    username: UsernameStr | None = None
    email: EmailStr | None = None


class UserRead(BaseModel):
    """Serialized user representation returned by API endpoints."""

    id: int
    username: str
    email: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
