# === Modules ===
import logging
import logging.config

from retrievix.core.config import get_settings


# === Logging Setup ===
def setup_logging() -> None:
    """
    Configure centralized application-wide logging
    """
    # === Load Application Settings ===
    settings = get_settings()

    log_level = settings.log_level.upper()

    # === Logging Configuration ===
    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,

        ## === Define the format in which log messages will be displayed ===
        "formatters" : {
            "standard": {
                "format": (
                    "%(asctime)s | %(levelname)-8s | "
                    "%(name)s:%(lineno)d | %(messages)s"
                ),
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },

        ## ===Configure the console handler ===
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": log_level,
                "formatter": "standard",
                "stream": "ext://sys.stdout",
            },
        },

        ## === Configure the root logger ===
        "root": {
            "level": log_level,
            "handlers": ["console"],
        },
    }

    logging.config.dictConfigClass(logging_config)

def get_logger(name: str) -> logging.Logger:
    """
    Return a logger associated with the given module name.
    """
    return logging.getLogger(name)