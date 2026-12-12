from typing import Any


class APIError(Exception):
    def __init__(
        self,
        status_code: int,
        message: str,
        code: str,
        details: Any | None = None,
    ) -> None:
        self.status_code = status_code
        self.message = message
        self.code = code
        self.details = details
        super().__init__(message)
