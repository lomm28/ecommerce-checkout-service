import logging.config

from src.core import settings

CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {"format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"}
    },
    "handlers": {
        "stdout": {
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
            "formatter": "default",
        }
    },
    "loggers": {
        "": {
            "handlers": ["stdout"],
            "level": settings.LOG_LEVEL,
        },
        "checkout_service": {
            "handlers": ["stdout"],
            "propagate": False,
            "level": settings.LOG_LEVEL,
        },
        "uvicorn.error": {
            "handlers": ["stdout"],
            "level": settings.LOG_LEVEL,
            "propagate": False,
        },
        "uvicorn.access": {
            "handlers": ["stdout"],
            "level": settings.LOG_LEVEL,
            "propagate": False,
        },
        "a2a": {
            "handlers": ["stdout"],
            "level": "WARNING",
            "propagate": False,
        },
    },
}


def setup_logging():
    logging.config.dictConfig(CONFIG)
