from collections.abc import Iterator
from datetime import date, timedelta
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
def room_client(backend_config: BackendConfig) -> Iterator[httpx.Client]:
    with httpx.Client(
        base_url=backend_config.room_url,
        timeout=backend_config.timeout,
        headers={"Accept": "application/json"},
    ) as client:
        yield client


@pytest.fixture
def authorized_room_client(
    backend_config: BackendConfig,
    auth_token: str,
) -> Iterator[httpx.Client]:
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
    authorized_room_client: httpx.Client,
    room_payload: dict[str, object],
) -> Iterator[tuple[dict[str, object], dict[str, object]]]:
    with allure.step("Create a room as a test precondition"):
        response = authorized_room_client.post("/room/", json=room_payload)
        response.raise_for_status()
        room = response.json()

    yield room_payload, room

    with allure.step("Delete the test room"):
        response = authorized_room_client.delete(f"/room/{room['roomid']}")
        if response.status_code not in {httpx.codes.ACCEPTED, httpx.codes.NOT_FOUND}:
            response.raise_for_status()


@pytest.fixture
def deleted_room(
    authorized_room_client: httpx.Client,
    created_room: tuple[dict[str, object], dict[str, object]],
) -> tuple[dict[str, object], dict[str, object]]:
    _, room = created_room

    with allure.step("Delete a room as a test precondition"):
        response = authorized_room_client.delete(f"/room/{room['roomid']}")
        response.raise_for_status()

    return created_room


@pytest.fixture
def booking_client(backend_config: BackendConfig) -> Iterator[httpx.Client]:
    with httpx.Client(
        base_url=backend_config.base_url,
        timeout=backend_config.timeout,
        headers={"Accept": "application/json"},
    ) as client:
        yield client


@pytest.fixture
def authorized_booking_client(
    backend_config: BackendConfig,
    auth_token: str,
) -> Iterator[httpx.Client]:
    with httpx.Client(
        base_url=backend_config.base_url,
        timeout=backend_config.timeout,
        headers={"Accept": "application/json"},
        cookies={"token": auth_token},
    ) as client:
        yield client


@pytest.fixture
def booking_payload(
    created_room: tuple[dict[str, object], dict[str, object]],
) -> dict[str, object]:
    _, room = created_room
    checkin = date.today() + timedelta(days=30)
    checkout = checkin + timedelta(days=2)
    return {
        "roomid": room["roomid"],
        "firstname": "Sergey",
        "lastname": "Danilov",
        "depositpaid": True,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": checkout.isoformat(),
        },
    }


@pytest.fixture
def updated_booking_payload(booking_payload: dict[str, object]) -> dict[str, object]:
    checkin = date.today() + timedelta(days=40)
    checkout = checkin + timedelta(days=2)
    return booking_payload | {
        "firstname": "Alexander",
        "lastname": "Smith",
        "depositpaid": False,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": checkout.isoformat(),
        },
    }


@pytest.fixture
def created_booking(
    booking_client: httpx.Client,
    authorized_booking_client: httpx.Client,
    booking_payload: dict[str, object],
) -> Iterator[tuple[dict[str, object], dict[str, object]]]:
    with allure.step("Create a booking as a test precondition"):
        response = booking_client.post("/booking/", json=booking_payload)
        response.raise_for_status()
        booking = response.json()

    yield booking_payload, booking

    with allure.step("Delete the test booking"):
        response = authorized_booking_client.delete(f"/booking/{booking['bookingid']}")
        if response.status_code not in {httpx.codes.ACCEPTED, httpx.codes.NOT_FOUND}:
            response.raise_for_status()


@pytest.fixture
def deleted_booking(
    authorized_booking_client: httpx.Client,
    created_booking: tuple[dict[str, object], dict[str, object]],
) -> tuple[dict[str, object], dict[str, object]]:
    _, booking = created_booking

    with allure.step("Delete a booking as a test precondition"):
        response = authorized_booking_client.delete(f"/booking/{booking['bookingid']}")
        response.raise_for_status()

    return created_booking


@pytest.fixture
def message_client(backend_config: BackendConfig) -> Iterator[httpx.Client]:
    with httpx.Client(
        base_url=backend_config.message_url,
        timeout=backend_config.timeout,
        headers={"Accept": "application/json"},
    ) as client:
        yield client


@pytest.fixture
def authorized_message_client(
    backend_config: BackendConfig,
    auth_token: str,
) -> Iterator[httpx.Client]:
    with httpx.Client(
        base_url=backend_config.message_url,
        timeout=backend_config.timeout,
        headers={"Accept": "application/json"},
        cookies={"token": auth_token},
    ) as client:
        yield client


@pytest.fixture
def message_payload() -> dict[str, str]:
    unique_id = uuid4().hex
    return {
        "name": "Sergey Danilov",
        "email": f"sergey.danilov+{unique_id}@example.test",
        "phone": "12345678901",
        "subject": f"Automation test message {unique_id}",
        "description": "Message created by an automated API test.",
    }


@pytest.fixture
def created_message(
    message_client: httpx.Client,
    authorized_message_client: httpx.Client,
    message_payload: dict[str, str],
) -> Iterator[tuple[dict[str, str], dict[str, object]]]:
    with allure.step("Create a message as a test precondition"):
        response = message_client.post("/message/", json=message_payload)
        response.raise_for_status()
        message = response.json()

    yield message_payload, message

    with allure.step("Delete the test message"):
        response = authorized_message_client.delete(f"/message/{message['messageid']}")
        if response.status_code not in {httpx.codes.ACCEPTED, httpx.codes.NOT_FOUND}:
            response.raise_for_status()


@pytest.fixture
def deleted_message(
    authorized_message_client: httpx.Client,
    created_message: tuple[dict[str, str], dict[str, object]],
) -> tuple[dict[str, str], dict[str, object]]:
    _, message = created_message

    with allure.step("Delete a message as a test precondition"):
        response = authorized_message_client.delete(f"/message/{message['messageid']}")
        response.raise_for_status()

    return created_message
