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
