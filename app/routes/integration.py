from fastapi import APIRouter, Depends, Path
from typing import List
from app.models.schemas import PostResponse, UserSummaryResponse
from app.services.external_api_service import get_external_api_service, ExternalAPIService

router = APIRouter(prefix="", tags=["Integration Layer"])

@router.get("/fetch-data", response_model=List[PostResponse])
async def fetch_data(service: ExternalAPIService = Depends(get_external_api_service)) -> List[dict]:
    """
    Fetches raw posts data from the external API, cleanses and processes the payload
    by stripping detailed contents, extracting summaries, and re-mapping keys.
    """
    return await service.get_posts()

@router.get("/user-summary/{user_id}", response_model=UserSummaryResponse)
async def get_user_summary(
    user_id: int = Path(..., description="The ID of the user to summarize (must be 1 or greater)", ge=1),
    service: ExternalAPIService = Depends(get_external_api_service)
) -> dict:
    """
    Compiles profile information for a specific user alongside their processed posts.
    Calls user data and posts databases concurrently, filtering and merging the result.
    """
    return await service.get_user_summary(user_id)
