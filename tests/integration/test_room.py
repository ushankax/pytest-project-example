import allure
import httpx
import pytest

from test_framework.assertions import assert_deep_equal
from tests.integration.base import BaseApiTest

pytestmark = [pytest.mark.auth, pytest.mark.room]


@allure.feature("Room")
class TestRoomCrud(BaseApiTest):
    @allure.story("Create room")
    @allure.title("Administrator can create a room")
    def test_create_room(
        self,
        created_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, actual = created_room

        with allure.step("Check the created room"):
            assert isinstance(actual.get("roomid"), int)
            assert_deep_equal(payload, actual, exclude_paths="root['roomid']")

    @allure.story("Get room")
    @allure.title("User can get a room by ID")
    def test_get_room(
        self,
        room_client: httpx.Client,
        created_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, room = created_room

        with allure.step("Request the room by ID"):
            response = room_client.get(f"/room/{room['roomid']}")

        with allure.step("Check the returned room"):
            response.raise_for_status()
            actual = response.json()
            assert actual.get("roomid") == room["roomid"]
            assert_deep_equal(payload, actual, exclude_paths="root['roomid']")

    @allure.story("Update room")
    @allure.title("Administrator can update a room")
    def test_update_room(
        self,
        room_client: httpx.Client,
        created_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, room = created_room
        updated_room = payload | {
            "description": "Updated automation test room",
            "features": ["WiFi", "TV", "Safe"],
            "roomPrice": 275,
        }

        with allure.step("Update the room"):
            response = room_client.put(f"/room/{room['roomid']}", json=updated_room)

        with allure.step("Check the updated room"):
            response.raise_for_status()
            actual = response.json()
            assert actual.get("roomid") == room["roomid"]
            assert_deep_equal(updated_room, actual, exclude_paths="root['roomid']")

    @allure.story("Delete room")
    @allure.title("Administrator can delete a room")
    def test_delete_room(
        self,
        room_client: httpx.Client,
        created_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        _, room = created_room

        with allure.step("Delete the room"):
            response = room_client.delete(f"/room/{room['roomid']}")

        with allure.step("Check the deletion response"):
            expected = {"status_code": int(httpx.codes.ACCEPTED), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)
