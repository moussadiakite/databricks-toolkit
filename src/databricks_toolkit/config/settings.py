"""Configuration loader for ``~/.databricks-toolkit.yml``."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel

DEFAULT_CONFIG_PATH = Path.home() / ".databricks-toolkit.yml"


class AuthConfig(BaseModel):
    """Authentication section of the config file."""

    token: str | None = None
    client_id: str | None = None
    client_secret: str | None = None
    azure_token: str | None = None
    aws_profile: str | None = None


class Settings(BaseModel):
    """Root settings model loaded from the YAML config file."""

    host: str = ""
    auth: AuthConfig | None = None
    default_cluster_id: str | None = None
    log_level: str = "WARNING"


def load_settings(path: Path | None = None) -> Settings:
    """Load settings from the YAML config file.

    Args:
        path: Config file path. Defaults to ``~/.databricks-toolkit.yml``.

    Returns:
        Parsed ``Settings`` instance. Returns defaults when the file is missing.
    """
    config_path = path or DEFAULT_CONFIG_PATH
    if not config_path.exists():
        return Settings()

    raw = yaml.safe_load(config_path.read_text()) or {}
    return Settings(**raw)
