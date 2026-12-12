from fastapi import APIRouter

from app.utils.response import success_response

router = APIRouter()


@router.get("/health")
def health_check() -> dict:
    return success_response("Service is healthy", {"status": "ok"})
