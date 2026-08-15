from collections.abc import Iterator
from uuid import uuid4

import allure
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


@pytest.fixture
def room_client(backend_config: BackendConfig, auth_token: str) -> Iterator[httpx.Client]:
    with httpx.Client(
        base_url=backend_config.room_url,
        timeout=backend_config.timeout,
        headers={"Accept": "application/json"},
        cookies={"token": auth_token},
    ) as client:
        yield client


@pytest.fixture
def room_payload() -> dict[str, object]:
    return {
        "roomName": str(uuid4().int)[:8],
        "type": "Twin",
        "accessible": True,
        "image": "https://example.test/room.jpg",
        "description": "Automation test room",
        "features": ["WiFi", "TV"],
        "roomPrice": 250,
    }


@pytest.fixture
def created_room(
    room_client: httpx.Client,
    room_payload: dict[str, object],
) -> Iterator[tuple[dict[str, object], dict[str, object]]]:
    with allure.step("Create a room as a test precondition"):
        response = room_client.post("/room/", json=room_payload)
        response.raise_for_status()
        room = response.json()

    yield room_payload, room

    with allure.step("Delete the test room"):
        response = room_client.delete(f"/room/{room['roomid']}")
        if response.status_code not in {httpx.codes.ACCEPTED, httpx.codes.NOT_FOUND}:
            response.raise_for_status()
