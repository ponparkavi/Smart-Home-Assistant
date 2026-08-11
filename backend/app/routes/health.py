from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.health import HealthResponse

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse, summary="Check API availability")
def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Return a minimal public status response without exposing configuration secrets."""
    return HealthResponse(status="ok", service="smart-home-api", device_provider=settings.device_provider)
