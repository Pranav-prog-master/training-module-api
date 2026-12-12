from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

LessonTitleStr = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)
]
LessonDescriptionStr = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1)
]


class LessonCreate(BaseModel):
    """Payload to create a new lesson."""

    title: LessonTitleStr
    description: LessonDescriptionStr


class LessonUpdate(BaseModel):
    """Payload to partially update an existing lesson."""

    title: LessonTitleStr | None = None
    description: LessonDescriptionStr | None = None


class LessonRead(BaseModel):
    """Serialized lesson representation returned by API endpoints."""

    id: int
    title: str
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
