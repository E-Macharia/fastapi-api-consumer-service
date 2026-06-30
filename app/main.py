import time
import httpx
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.utils.logging_config import logger
from app.routes import health, integration

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages the lifecycle of resources. Specifically, initializes a single
    shared httpx.AsyncClient during startup and closes it during shutdown.
    This enables optimal connection pooling.
    """
    logger.info("Initializing API Consumer Service startup lifecycle...")
    
    # Configure high-performance HTTP connection pool limits
    limits = httpx.Limits(max_keepalive_connections=20, max_connections=100)
    app.state.http_client = httpx.AsyncClient(
        base_url=settings.EXTERNAL_API_BASE_URL,
        limits=limits
    )
    logger.info(f"Shared connection pool created. Target: {settings.EXTERNAL_API_BASE_URL}")
    
    yield
    
    logger.info("Shutting down API Consumer Service lifecycle...")
    await app.state.http_client.aclose()
    logger.info("Shared connection pool successfully closed.")


app = FastAPI(
    title="API Consumer Service",
    description=(
        "A production-ready integration layer demonstrating how to fetch, "
        "transform, cache, and govern integrations with external services."
    ),
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration to enable standard cross-origin frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request-Response Observability Middleware
@app.middleware("http")
async def request_logging_middleware(request: Request, call_next) -> JSONResponse:
    start_time = time.time()
    path = request.url.path
    query = request.url.query
    full_path = f"{path}?{query}" if query else path
    
    logger.info(f"HTTP Request: {request.method} {full_path}")
    
    try:
        response = await call_next(request)
        duration = time.time() - start_time
        logger.info(
            f"HTTP Response: {request.method} {full_path} - "
            f"Status Code: {response.status_code} - Duration: {duration:.3f}s"
        )
        return response
    except Exception as exc:
        duration = time.time() - start_time
        logger.error(
            f"HTTP Request Failed: {request.method} {full_path} - "
            f"Error: {str(exc)} - Duration: {duration:.3f}s"
        )
        raise exc

# Fallback exception handler to hide implementation traces from raw client responses
@app.exception_handler(Exception)
async def custom_global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error(f"Global exception caught on request {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred in the integration layer."}
    )

# Root redirect to swagger documentation
@app.get("/", include_in_schema=False)
async def redirect_to_docs() -> RedirectResponse:
    return RedirectResponse(url="/docs")

# Register routes
app.include_router(health.router)
app.include_router(integration.router)
