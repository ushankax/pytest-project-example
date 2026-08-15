import httpx
import pytest
from deepdiff import DeepDiff

from test_framework.config import BackendConfig


def test_login_returns_token_cookie(
    auth_client: httpx.Client,
    backend_config: BackendConfig,
) -> None:
    response = auth_client.post(
        "/auth/login",
        json={
            "username": backend_config.username,
            "password": backend_config.password,
        },
    )

    actual = {
        "status_code": response.status_code,
        "content": response.content,
        "cookie_names": set(response.cookies.keys()),
    }
    expected = {
        "status_code": int(httpx.codes.OK),
        "content": b"",
        "cookie_names": {"token"},
    }

    assert not DeepDiff(expected, actual)
    assert response.cookies["token"]


def test_login_rejects_wrong_password(
    auth_client: httpx.Client,
    backend_config: BackendConfig,
) -> None:
    credentials = {
        "username": backend_config.username,
        "password": "wrong-password",
    }

    _assert_login_rejected(auth_client, credentials)


@pytest.mark.parametrize("missing_field", ["username", "password"])
def test_login_requires_credentials(
    auth_client: httpx.Client,
    backend_config: BackendConfig,
    missing_field: str,
) -> None:
    credentials = {
        "username": backend_config.username,
        "password": backend_config.password,
    }
    credentials.pop(missing_field)

    _assert_login_rejected(auth_client, credentials)


def _assert_login_rejected(
    auth_client: httpx.Client,
    credentials: dict[str, str],
) -> None:

    response = auth_client.post("/auth/login", json=credentials)

    actual = {
        "status_code": response.status_code,
        "content": response.content,
        "cookies": dict(response.cookies),
    }
    expected = {
        "status_code": int(httpx.codes.FORBIDDEN),
        "content": b"",
        "cookies": {},
    }

    assert not DeepDiff(expected, actual)
