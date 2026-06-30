import asyncio
from functools import wraps
from typing import Any, Callable, Type, Tuple, Union
import httpx
from app.utils.logging_config import logger

def async_retry(
    exceptions: Union[Type[Exception], Tuple[Type[Exception], ...]] = (httpx.RequestError, httpx.HTTPError),
    max_retries: int = 3,
    backoff_factor: float = 2.0
) -> Callable[..., Any]:
    """
    Decorator that retries an async function when specified exceptions are raised.
    Implements exponential backoff: sleep_time = backoff_factor * (2 ** attempt).
    
    :param exceptions: Exception type or tuple of exception types to catch and retry.
    :param max_retries: Number of retries before propagating the exception.
    :param backoff_factor: Multiplier for exponential backoff sleep duration.
    """
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            attempt = 0
            while True:
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    # Do not retry on client-side HTTP status errors (4xx)
                    if isinstance(e, httpx.HTTPStatusError) and e.response.status_code < 500:
                        raise e

                    attempt += 1
                    if attempt > max_retries:
                        logger.error(
                            f"Function '{func.__name__}' failed after {max_retries} retries. "
                            f"Exception: {e}"
                        )
                        raise e

                    
                    # Calculate exponential sleep: backoff_factor * 2^(attempt-1)
                    sleep_time = backoff_factor * (2 ** (attempt - 1))
                    logger.warning(
                        f"Attempt {attempt}/{max_retries} failed for '{func.__name__}'. "
                        f"Retrying in {sleep_time:.2f}s. Exception: {e}"
                    )
                    await asyncio.sleep(sleep_time)
        return wrapper
    return decorator
