from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CompletionCreate(BaseModel):
    user_id: int = Field(gt=0)
    lesson_id: int = Field(gt=0)


class CompletionRead(BaseModel):
    id: int
    user_id: int
    lesson_id: int
    completed_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LessonCompletionStatus(BaseModel):
    user_id: int
    lesson_id: int
    completed: bool
    completion: CompletionRead | None
