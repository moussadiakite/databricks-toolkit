"""Multi-method authentication for the Databricks REST API.

Supports Personal Access Token, OAuth M2M, Azure AD, and AWS Profile
authentication. The factory function ``resolve_auth`` auto-detects the
appropriate provider from environment variables or the config file.
"""

from __future__ import annotations

import abc
import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from databricks_toolkit.config.settings import Settings


class AuthError(Exception):
    """Raised when authentication cannot be resolved."""


class AuthProvider(abc.ABC):
    """Abstract base for all authentication providers."""

    @abc.abstractmethod
    def get_headers(self) -> dict[str, str]:
        """Return HTTP headers required for authenticated requests."""

    @property
    @abc.abstractmethod
    def method_name(self) -> str:
        """Human-readable name of the auth method."""


@dataclass(frozen=True)
class TokenAuth(AuthProvider):
    """Personal Access Token authentication."""

    token: str

    def get_headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"}

    @property
    def method_name(self) -> str:
        return "Personal Access Token"


@dataclass(frozen=True)
class OAuthM2MAuth(AuthProvider):
    """OAuth Machine-to-Machine (client credentials) authentication."""

    client_id: str
    client_secret: str

    def get_headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.client_secret}",
            "X-Databricks-Client-Id": self.client_id,
        }

    @property
    def method_name(self) -> str:
        return "OAuth M2M"


@dataclass(frozen=True)
class AzureADAuth(AuthProvider):
    """Azure Active Directory token authentication."""

    azure_token: str

    def get_headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.azure_token}"}

    @property
    def method_name(self) -> str:
        return "Azure AD"


@dataclass(frozen=True)
class AWSProfileAuth(AuthProvider):
    """AWS Profile-based authentication."""

    profile: str
    token: str

    def get_headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token}",
            "X-Databricks-AWS-Profile": self.profile,
        }

    @property
    def method_name(self) -> str:
        return f"AWS Profile ({self.profile})"


def resolve_auth(settings: Settings | None = None) -> AuthProvider:
    """Auto-detect and return the appropriate auth provider.

    Resolution order:
        1. ``DATABRICKS_TOKEN`` environment variable -> TokenAuth
        2. ``DATABRICKS_CLIENT_ID`` + ``DATABRICKS_CLIENT_SECRET`` -> OAuthM2MAuth
        3. ``AZURE_DATABRICKS_TOKEN`` -> AzureADAuth
        4. ``AWS_PROFILE`` + ``DATABRICKS_TOKEN`` -> AWSProfileAuth
        5. Values from the ``settings`` config file
        6. Raise ``AuthError``

    Args:
        settings: Optional loaded settings from config file.

    Returns:
        A configured ``AuthProvider`` instance.

    Raises:
        AuthError: If no valid auth method can be resolved.
    """
    token = os.environ.get("DATABRICKS_TOKEN")
    if token:
        return TokenAuth(token=token)

    client_id = os.environ.get("DATABRICKS_CLIENT_ID")
    client_secret = os.environ.get("DATABRICKS_CLIENT_SECRET")
    if client_id and client_secret:
        return OAuthM2MAuth(client_id=client_id, client_secret=client_secret)

    azure_token = os.environ.get("AZURE_DATABRICKS_TOKEN")
    if azure_token:
        return AzureADAuth(azure_token=azure_token)

    aws_profile = os.environ.get("AWS_PROFILE")
    if aws_profile and token:
        return AWSProfileAuth(profile=aws_profile, token=token)

    if settings and settings.auth:
        auth_cfg = settings.auth
        if auth_cfg.token:
            return TokenAuth(token=auth_cfg.token)
        if auth_cfg.client_id and auth_cfg.client_secret:
            return OAuthM2MAuth(
                client_id=auth_cfg.client_id,
                client_secret=auth_cfg.client_secret,
            )

    raise AuthError(
        "No authentication method found. Set DATABRICKS_TOKEN or configure "
        "~/.databricks-toolkit.yml. See: dbtk --help"
    )
