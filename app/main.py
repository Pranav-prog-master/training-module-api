from contextlib import asynccontextmanager
import logging
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import Settings, get_settings
from app.core.exceptions import APIError
from app.database.base import Base
from app.database.connection import create_database_engine, create_session_factory
from app.models import Lesson, User
from app.routes import completions, health, lessons, users
from app.utils.response import error_response

logger = logging.getLogger(__name__)


def seed_mock_data(db: Session) -> None:
    users_to_seed = [
        ("alex", "alex@example.com"),
        ("jordan", "jordan@example.com"),
        ("sam", "sam@example.com"),
    ]
    lessons_to_seed = [
        ("Workplace Safety", "Learn essential workplace safety practices."),
        ("Data Privacy", "Understand how to handle personal and sensitive data."),
        ("Security Awareness", "Recognize common security risks and safe practices."),
    ]

    for username, email in users_to_seed:
        if db.scalar(select(User).where(User.username == username)) is None:
            db.add(User(username=username, email=email))
    for title, description in lessons_to_seed:
        if db.scalar(select(Lesson).where(Lesson.title == title)) is None:
            db.add(Lesson(title=title, description=description))
    db.commit()


def create_app(
    settings: Settings | None = None,
    session_factory_override: sessionmaker[Session] | None = None,
) -> FastAPI:
    app_settings = settings or get_settings()
    engine = create_database_engine(app_settings.database_url)
    session_factory = session_factory_override or create_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        Base.metadata.create_all(bind=engine)
        with session_factory() as db:
            seed_mock_data(db)
        yield
        engine.dispose()

    app = FastAPI(title=app_settings.app_name, debug=app_settings.debug, lifespan=lifespan)
    app.state.engine = engine
    app.state.session_factory = session_factory

    @app.get("/")
    def root() -> dict:
        return {
            "success": True,
            "message": f"{app_settings.app_name} is running",
            "data": {
                "docs": "/docs",
                "health": "/api/v1/health",
                "api_base": "/api/v1",
            },
        }

    app.include_router(health.router, prefix="/api/v1")
    app.include_router(users.router, prefix="/api/v1")
    app.include_router(lessons.router, prefix="/api/v1")
    app.include_router(completions.router, prefix="/api/v1")

    @app.exception_handler(APIError)
    async def handle_api_error(_: Request, exc: APIError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(exc.message, exc.code, exc.details),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _: Request, exc: RequestValidationError
    ) -> JSONResponse:
        details = [
            {"field": ".".join(str(part) for part in error["loc"]), "message": error["msg"]}
            for error in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=error_response(
                "Request validation failed", "VALIDATION_ERROR", details
            ),
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_error(
        _: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        code = {
            400: "BAD_REQUEST",
            404: "NOT_FOUND",
            409: "CONFLICT",
        }.get(exc.status_code, "HTTP_ERROR")
        message = exc.detail if isinstance(exc.detail, str) else "Request failed"
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(message, code),
            headers=exc.headers,
        )

    @app.exception_handler(SQLAlchemyError)
    async def handle_database_error(_: Request, exc: SQLAlchemyError) -> JSONResponse:
        logger.exception("Database request failed", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content=error_response("An internal server error occurred", "INTERNAL_ERROR"),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled request error", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content=error_response("An internal server error occurred", "INTERNAL_ERROR"),
        )

    return app


app = create_app()
