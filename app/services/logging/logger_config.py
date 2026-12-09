import logging
import os
import sys
from logging.handlers import TimedRotatingFileHandler
from typing import Optional

from pydantic import Field

from app.config.env_settings import EnvSettings


class LoggingSettings(EnvSettings):
    level: str = Field("INFO", validation_alias="LOG_LEVEL")
    dir: Optional[str] = Field(None, validation_alias="LOG_DIR")


def setup_logging(log_level: int | str | None = None) -> None:
    settings = LoggingSettings.get()
    if isinstance(log_level, str):
        resolved_level = getattr(logging, log_level.upper(), logging.INFO)
    elif isinstance(log_level, int):
        resolved_level = log_level
    else:
        resolved_level = getattr(logging, settings.level.upper(), logging.INFO)

    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    handlers: list[logging.Handler] = []

    if settings.dir:
        os.makedirs(settings.dir, exist_ok=True)
        file_handler = TimedRotatingFileHandler(
            os.path.join(settings.dir, "fuzzy_travel.log"),
            when="midnight",
            interval=1,
            backupCount=30,
            encoding="utf-8",
            delay=True,
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(resolved_level)
        file_handler.suffix = "%Y-%m-%d"
        handlers.append(file_handler)

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    stream_handler.setLevel(resolved_level)
    handlers.append(stream_handler)

    logging.basicConfig(level=resolved_level, handlers=handlers, force=True)
