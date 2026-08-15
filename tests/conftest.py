from collections.abc import Iterator

import httpx
import pytest

from test_framework.config import BackendConfig


@pytest.fixture
def backend_config() -> BackendConfig:
    return BackendConfig()


@pytest.fixture
def backend_client(backend_config: BackendConfig) -> Iterator[httpx.Client]:
    with httpx.Client(
        base_url=backend_config.base_url,
        timeout=backend_config.timeout,
        headers={"Accept": "application/json"},
    ) as client:
        yield client


@pytest.fixture
def auth_client(backend_config: BackendConfig) -> Iterator[httpx.Client]:
    with httpx.Client(
        base_url=backend_config.auth_url,
        timeout=backend_config.timeout,
        headers={"Accept": "application/json"},
    ) as client:
        yield client


@pytest.fixture
def auth_token(auth_client: httpx.Client, backend_config: BackendConfig) -> str:
    response = auth_client.post(
        "/auth/login",
        json={
            "username": backend_config.username,
            "password": backend_config.password,
        },
    )
    response.raise_for_status()
    return response.cookies["token"]
