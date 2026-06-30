import httpx
import asyncio
from typing import List, Dict, Any, Optional
from fastapi import HTTPException, status, Request
from app.config.settings import settings
from app.utils.cache import cache
from app.utils.retry import async_retry
from app.utils.logging_config import logger

class ExternalAPIService:
    """
    Service layer to handle connection, integration, caching, and retries
    with the JSONPlaceholder external API.
    """
    def __init__(self, client: httpx.AsyncClient) -> None:
        self.client = client
        self.base_url = settings.EXTERNAL_API_BASE_URL.rstrip('/')
        self.timeout = settings.API_TIMEOUT_SECONDS

    @async_retry(
        exceptions=(httpx.RequestError, httpx.HTTPStatusError),
        max_retries=settings.MAX_RETRIES,
        backoff_factor=settings.RETRY_BACKOFF_FACTOR
    )
    async def _api_get(self, path: str) -> Any:
        """
        Performs an asynchronous GET request to the external API.
        Protected with exponential backoff retry logic.
        """
        url = f"{self.base_url}/{path.lstrip('/')}"
        logger.info(f"Initiating external GET call to: {url}")
        
        try:
            response = await self.client.get(url, timeout=self.timeout)
            # Raise exception if status is 4xx or 5xx
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            logger.error(f"External API error status {exc.response.status_code} for path {path}: {exc}")
            raise exc
        except httpx.RequestError as exc:
            logger.error(f"Network error trying to connect to external path {path}: {exc}")
            raise exc

    async def get_posts(self) -> List[Dict[str, Any]]:
        """
        Fetches posts, transforms the JSON output, and applies caching.
        """
        cache_key = "posts:all"
        cached_data = await cache.get(cache_key)
        if cached_data is not None:
            return cached_data

        try:
            raw_posts = await self._api_get("posts")
            
            # Data Processing: filter out the long body, keep first 80 characters as a snippet, and rename fields
            transformed_posts = []
            for post in raw_posts:
                body = post.get("body", "")
                snippet = body[:80] + "..." if len(body) > 80 else body
                
                transformed_posts.append({
                    "id": post.get("id"),
                    "userId": post.get("userId"),
                    "title": post.get("title"),
                    "snippet": snippet.replace("\n", " ")  # Clean newlines for cleaner response
                })
            
            # Cache the transformed data
            await cache.set(cache_key, transformed_posts, settings.CACHE_TTL_SECONDS)
            return transformed_posts

        except httpx.HTTPStatusError as exc:
            raise HTTPException(
                status_code=exc.response.status_code,
                detail=f"External API error occurred: {exc.response.text}"
            )
        except Exception as exc:
            logger.error(f"Unexpected failure in get_posts: {exc}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to communicate with external API: {str(exc)}"
            )

    async def get_user_summary(self, user_id: int) -> Dict[str, Any]:
        """
        Compiles user details and their associated posts into a combined object.
        Uses asyncio.gather to pull user details and user posts in parallel.
        """
        cache_key = f"user_summary:{user_id}"
        cached_data = await cache.get(cache_key)
        if cached_data is not None:
            return cached_data

        try:
            # Parallel API calls using asyncio.gather
            user_task = self._api_get(f"users/{user_id}")
            posts_task = self._api_get(f"posts?userId={user_id}")
            
            user_data, user_posts = await asyncio.gather(user_task, posts_task)

            # Data Processing: Transform user's posts
            transformed_posts = []
            for post in user_posts:
                body = post.get("body", "")
                snippet = body[:80] + "..." if len(body) > 80 else body
                transformed_posts.append({
                    "id": post.get("id"),
                    "userId": post.get("userId"),
                    "title": post.get("title"),
                    "snippet": snippet.replace("\n", " ")
                })

            # Data Processing: Flatten nested address and company info
            address = user_data.get("address", {})
            company = user_data.get("company", {})

            summary = {
                "user_id": user_data.get("id"),
                "full_name": user_data.get("name"),
                "username": user_data.get("username"),
                "email": user_data.get("email"),
                "city": address.get("city", "Unknown"),
                "company_name": company.get("name", "Unknown"),
                "posts": transformed_posts
            }

            # Cache the user summary
            await cache.set(cache_key, summary, settings.CACHE_TTL_SECONDS)
            return summary

        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            if status_code == 404:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"User with ID {user_id} was not found on the external service."
                )
            raise HTTPException(
                status_code=status_code,
                detail=f"External API error occurred: {exc.response.text}"
            )
        except Exception as exc:
            logger.error(f"Unexpected failure in get_user_summary for user {user_id}: {exc}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to build user summary: {str(exc)}"
            )

# Dependency injection provider for FastAPI endpoints
def get_external_api_service(request: Request) -> ExternalAPIService:
    """
    Extracts the globally managed AsyncClient from the app state
    and returns a clean, request-scoped instance of ExternalAPIService.
    """
    return ExternalAPIService(client=request.app.state.http_client)
