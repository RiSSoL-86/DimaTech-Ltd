from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app_settings import settings
from core.database import engine
from services.api.common.exceptions import EmailAlreadyExistsError
from services.api.urls import router as api_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
    """Application lifespan: release the connection pool on shutdown."""
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.project_name,
    debug=settings.debug,
    lifespan=lifespan,
)


@app.exception_handler(EmailAlreadyExistsError)
async def email_already_exists_handler(
    _request: Request,
    _exc: EmailAlreadyExistsError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "A user with this email already exists."},
    )


app.include_router(api_router)


@app.get("/health", tags=["service"])
async def health() -> dict[str, str]:
    """Liveness probe for the container and orchestrator."""
    return {"status": "ok"}
