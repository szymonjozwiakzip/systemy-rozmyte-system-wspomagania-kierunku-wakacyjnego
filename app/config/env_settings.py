from functools import cache
from typing import Self

from pydantic_settings import BaseSettings, SettingsConfigDict


@cache
def _load(settings_cls: type["EnvSettings"]) -> "EnvSettings":
    return settings_cls()


class EnvSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore",
        frozen=True,
        str_strip_whitespace=True,
    )

    @classmethod
    def get(cls) -> Self:
        return _load(cls)  # type: ignore[return-value]
