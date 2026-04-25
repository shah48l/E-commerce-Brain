import sys
import os
from loguru import logger


def setup_logging(debug: bool = False):
    logger.remove()

    log_level = "DEBUG" if debug else "INFO"

    # Human readable console output
    logger.add(
        sys.stdout,
        level=log_level,
        format=(
            "\n<green>🕐 {time:HH:mm:ss}</green> "
            "<level>[{level}]</level>\n"
            "  📍 {name}:{line}\n"
            "  💬 {message}\n"
        ),
        colorize=True
    )

    # JSON file logs for production
    logger.add(
        "logs/app.log",
        level="INFO",
        rotation="100 MB",
        retention="30 days",
        serialize=True
    )

    return logger