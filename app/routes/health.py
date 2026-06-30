from fastapi import APIRouter, Depends
from datetime import datetime, timezone
from app.models.schemas import HealthResponse
from app.config.settings import settings
from app.services.external_api_service import get_external_api_service, ExternalAPIService

router = APIRouter(tags=["System Health"])

@router.get("/health", response_model=HealthResponse)
async def check_health(service: ExternalAPIService = Depends(get_external_api_service)) -> dict:
    """
    Performs system health diagnostics, checking internal server status
    as well as connectivity status to the external backend service.
    """
    external_api_status = "healthy"
    try:
        # Perform a quick, lightweight connection test to the external API
        response = await service.client.get(f"{service.base_url}/posts/1", timeout=2.0)
        response.raise_for_status()
    except Exception:
        # If external API is down, reflect this in the response
        external_api_status = "unhealthy"

    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "external_api_status": external_api_status,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
