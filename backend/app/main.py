from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routes.health import router as health_router
from app.routes.auth import router as auth_router
from app.routes.devices import router as devices_router
from app.routes.rooms import router as rooms_router
from app.routes.activity import router as activity_router
from app.routes.automations import router as automations_router
from app.routes.assistant import router as assistant_router
from app.routes.websocket import router as websocket_router
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.services.seed import seed_development_home


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize ephemeral development storage when that mode is enabled."""
    settings = get_settings()
    if settings.temporary_storage:
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as session:
            seed_development_home(session)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="AI Smart Home Assistant API",
        version="0.1.0",
        description="Backend API for the AI Smart Home Assistant.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )
    app.include_router(health_router, prefix="/api/v1")
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(devices_router, prefix="/api/v1")
    app.include_router(rooms_router, prefix="/api/v1")
    app.include_router(activity_router, prefix="/api/v1")
    app.include_router(automations_router, prefix="/api/v1")
    app.include_router(assistant_router, prefix="/api/v1")
    app.include_router(websocket_router)
    return app


app = create_app()
