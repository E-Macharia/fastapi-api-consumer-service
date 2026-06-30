import logging
import sys

def setup_logging() -> logging.Logger:
    """
    Configures and returns a standard logger for the application.
    Ensures logs are printed to stdout, which is the standard behavior in containerized environments.
    """
    logger = logging.getLogger("api_consumer")
    logger.setLevel(logging.INFO)

    # Avoid adding handlers multiple times if the configuration is reloaded
    if not logger.handlers:
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setLevel(logging.INFO)
        
        # Format logs with timestamp, severity level, module name, and the message
        formatter = logging.Formatter(
            fmt="[%(asctime)s] %(levelname)s in %(module)s (Line: %(lineno)d): %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
        
    return logger

logger = setup_logging()
