from typing import Any


def success_response(message: str, data: Any) -> dict[str, Any]:
    return {"success": True, "message": message, "data": data}


def error_response(
    message: str, code: str, details: Any | None = None
) -> dict[str, Any]:
    error: dict[str, Any] = {"code": code}
    if details is not None:
        error["details"] = details
    return {"success": False, "message": message, "error": error}
