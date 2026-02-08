"""Tests for authentication providers."""

from __future__ import annotations

import os
from unittest.mock import patch

import pytest

from databricks_toolkit.client.auth import (
    AWSProfileAuth,
    AuthError,
    AzureADAuth,
    OAuthM2MAuth,
    TokenAuth,
    resolve_auth,
)
from databricks_toolkit.config.settings import AuthConfig, Settings


class TestTokenAuth:
    def test_headers(self, token_auth: TokenAuth) -> None:
        headers = token_auth.get_headers()
        assert headers == {"Authorization": "Bearer dapi-test-token"}

    def test_method_name(self, token_auth: TokenAuth) -> None:
        assert token_auth.method_name == "Personal Access Token"


class TestOAuthM2MAuth:
    def test_headers(self) -> None:
        auth = OAuthM2MAuth(client_id="cid", client_secret="csecret")
        headers = auth.get_headers()
        assert headers["Authorization"] == "Bearer csecret"
        assert headers["X-Databricks-Client-Id"] == "cid"

    def test_method_name(self) -> None:
        auth = OAuthM2MAuth(client_id="cid", client_secret="csecret")
        assert auth.method_name == "OAuth M2M"


class TestAzureADAuth:
    def test_headers(self) -> None:
        auth = AzureADAuth(azure_token="az-token")
        assert auth.get_headers() == {"Authorization": "Bearer az-token"}

    def test_method_name(self) -> None:
        auth = AzureADAuth(azure_token="az-token")
        assert auth.method_name == "Azure AD"


class TestAWSProfileAuth:
    def test_headers(self) -> None:
        auth = AWSProfileAuth(profile="prod", token="tok")
        headers = auth.get_headers()
        assert headers["X-Databricks-AWS-Profile"] == "prod"

    def test_method_name(self) -> None:
        auth = AWSProfileAuth(profile="prod", token="tok")
        assert "prod" in auth.method_name


class TestResolveAuth:
    @patch.dict(os.environ, {"DATABRICKS_TOKEN": "env-token"}, clear=False)
    def test_token_from_env(self) -> None:
        auth = resolve_auth()
        assert isinstance(auth, TokenAuth)
        assert auth.token == "env-token"

    @patch.dict(
        os.environ,
        {"DATABRICKS_CLIENT_ID": "cid", "DATABRICKS_CLIENT_SECRET": "csec"},
        clear=False,
    )
    def test_oauth_from_env(self) -> None:
        # Remove DATABRICKS_TOKEN if present to avoid short-circuit
        env = os.environ.copy()
        env.pop("DATABRICKS_TOKEN", None)
        with patch.dict(os.environ, env, clear=True):
            os.environ["DATABRICKS_CLIENT_ID"] = "cid"
            os.environ["DATABRICKS_CLIENT_SECRET"] = "csec"
            auth = resolve_auth()
            assert isinstance(auth, OAuthM2MAuth)

    @patch.dict(os.environ, {"AZURE_DATABRICKS_TOKEN": "az-tok"}, clear=True)
    def test_azure_from_env(self) -> None:
        auth = resolve_auth()
        assert isinstance(auth, AzureADAuth)

    def test_token_from_settings(self) -> None:
        settings = Settings(auth=AuthConfig(token="cfg-token"))
        with patch.dict(os.environ, {}, clear=True):
            auth = resolve_auth(settings)
        assert isinstance(auth, TokenAuth)
        assert auth.token == "cfg-token"

    def test_oauth_from_settings(self) -> None:
        settings = Settings(auth=AuthConfig(client_id="cid", client_secret="csec"))
        with patch.dict(os.environ, {}, clear=True):
            auth = resolve_auth(settings)
        assert isinstance(auth, OAuthM2MAuth)

    def test_no_auth_raises(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(AuthError):
                resolve_auth()
