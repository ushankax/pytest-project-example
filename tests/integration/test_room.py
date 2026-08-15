import allure
import httpx
import pytest

from test_framework.assertions import assert_deep_equal
from tests.integration.base import BaseApiTest

pytestmark = [pytest.mark.auth, pytest.mark.room]


@allure.feature("Room")
class TestRoomApi(BaseApiTest):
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

    @allure.story("Get rooms")
    @allure.title("User can find a room in the room list")
    def test_get_rooms(
        self,
        room_client: httpx.Client,
        created_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, room = created_room

        with allure.step("Request the room list without an authentication token"):
            response = room_client.get("/room/")

        with allure.step("Find and check the created room"):
            response.raise_for_status()
            rooms = response.json()["rooms"]
            rooms_by_id = {item["roomid"]: item for item in rooms}
            actual = rooms_by_id.get(room["roomid"])
            assert_deep_equal(payload, actual, exclude_paths="root['roomid']")

    @allure.story("Update room")
    @allure.title("Administrator can update a room")
    def test_update_room(
        self,
        authorized_room_client: httpx.Client,
        created_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, room = created_room
        updated_room = payload | {
            "description": "Updated automation test room",
            "features": ["WiFi", "TV", "Safe"],
            "roomPrice": 275,
        }

        with allure.step("Update the room"):
            response = authorized_room_client.put(f"/room/{room['roomid']}", json=updated_room)

        with allure.step("Check the updated room"):
            response.raise_for_status()
            actual = response.json()
            assert actual.get("roomid") == room["roomid"]
            assert_deep_equal(updated_room, actual, exclude_paths="root['roomid']")

    @allure.story("Delete room")
    @allure.title("Administrator can delete a room")
    def test_delete_room(
        self,
        authorized_room_client: httpx.Client,
        created_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        _, room = created_room

        with allure.step("Delete the room"):
            response = authorized_room_client.delete(f"/room/{room['roomid']}")

        with allure.step("Check the deletion response"):
            expected = {"status_code": int(httpx.codes.ACCEPTED), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)

    @allure.story("Room authorization")
    @allure.title("Anonymous user cannot create a room")
    def test_create_room_requires_authentication(
        self,
        room_client: httpx.Client,
        room_payload: dict[str, object],
    ) -> None:
        with allure.step("Create a room without an authentication token"):
            response = room_client.post("/room/", json=room_payload)

        with allure.step("Check that access is forbidden"):
            assert_deep_equal(
                {"status_code": int(httpx.codes.FORBIDDEN), "content": b""},
                {"status_code": response.status_code, "content": response.content},
            )

    @allure.story("Room authorization")
    @allure.title("Anonymous user cannot update a room")
    def test_update_room_requires_authentication(
        self,
        room_client: httpx.Client,
        created_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, room = created_room

        with allure.step("Update the room without an authentication token"):
            response = room_client.put(f"/room/{room['roomid']}", json=payload)

        with allure.step("Check that access is forbidden"):
            assert_deep_equal(
                {"status_code": int(httpx.codes.FORBIDDEN), "content": b""},
                {"status_code": response.status_code, "content": response.content},
            )

    @allure.story("Room authorization")
    @allure.title("Anonymous user cannot delete a room")
    def test_delete_room_requires_authentication(
        self,
        room_client: httpx.Client,
        created_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        _, room = created_room
        room_path = f"/room/{room['roomid']}"

        with allure.step("Delete the room without an authentication token"):
            response = room_client.delete(room_path)

        with allure.step("Check that access is forbidden"):
            assert_deep_equal(
                {"status_code": int(httpx.codes.FORBIDDEN), "content": b""},
                {"status_code": response.status_code, "content": response.content},
            )

        with allure.step("Check that the room was not deleted"):
            response = room_client.get(room_path)
            response.raise_for_status()

    @pytest.mark.parametrize("missing_field", ["roomName", "type", "roomPrice"])
    @allure.story("Room validation")
    @allure.title("Room creation requires the {missing_field} field")
    def test_create_room_requires_mandatory_fields(
        self,
        authorized_room_client: httpx.Client,
        room_payload: dict[str, object],
        missing_field: str,
    ) -> None:
        with allure.step(f"Prepare a room without {missing_field}"):
            invalid_payload = room_payload.copy()
            invalid_payload.pop(missing_field)

        with allure.step("Create the room"):
            response = authorized_room_client.post("/room/", json=invalid_payload)

        with allure.step("Check the validation error"):
            error = response.json()
            expected = {
                "status_code": int(httpx.codes.BAD_REQUEST),
                "errorCode": int(httpx.codes.BAD_REQUEST),
                "error": "BAD_REQUEST",
            }
            actual = {
                "status_code": response.status_code,
                "errorCode": error.get("errorCode"),
                "error": error.get("error"),
            }
            assert_deep_equal(expected, actual)

    @pytest.mark.parametrize(
        ("field", "invalid_value"),
        [("roomName", ""), ("roomPrice", -1)],
    )
    @allure.story("Room validation")
    @allure.title("Room creation rejects an invalid {field}")
    def test_create_room_rejects_invalid_values(
        self,
        authorized_room_client: httpx.Client,
        room_payload: dict[str, object],
        field: str,
        invalid_value: object,
    ) -> None:
        with allure.step(f"Prepare a room with an invalid {field}"):
            invalid_payload = room_payload | {field: invalid_value}

        with allure.step("Create the room"):
            response = authorized_room_client.post("/room/", json=invalid_payload)

        with allure.step("Check the validation error"):
            error = response.json()
            expected = {
                "status_code": int(httpx.codes.BAD_REQUEST),
                "errorCode": int(httpx.codes.BAD_REQUEST),
                "error": "BAD_REQUEST",
            }
            actual = {
                "status_code": response.status_code,
                "errorCode": error.get("errorCode"),
                "error": error.get("error"),
            }
            assert_deep_equal(expected, actual)

    @pytest.mark.xfail(reason="Backend returns 500 instead of 404 for a missing room")
    @allure.story("Missing room")
    @allure.title("User gets not found for a deleted room")
    def test_get_deleted_room_returns_not_found(
        self,
        room_client: httpx.Client,
        deleted_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        _, room = deleted_room

        with allure.step("Request the deleted room"):
            response = room_client.get(f"/room/{room['roomid']}")

        with allure.step("Check that the room is not found"):
            expected = {"status_code": int(httpx.codes.NOT_FOUND), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)

    @allure.story("Missing room")
    @allure.title("Administrator cannot update a deleted room")
    def test_update_deleted_room_returns_not_found(
        self,
        authorized_room_client: httpx.Client,
        deleted_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, room = deleted_room

        with allure.step("Update the deleted room"):
            response = authorized_room_client.put(f"/room/{room['roomid']}", json=payload)

        with allure.step("Check that the room is not found"):
            expected = {"status_code": int(httpx.codes.NOT_FOUND), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)

    @allure.story("Missing room")
    @allure.title("Administrator cannot delete an already deleted room")
    def test_delete_deleted_room_returns_not_found(
        self,
        authorized_room_client: httpx.Client,
        deleted_room: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        _, room = deleted_room

        with allure.step("Delete the room again"):
            response = authorized_room_client.delete(f"/room/{room['roomid']}")

        with allure.step("Check that the room is not found"):
            expected = {"status_code": int(httpx.codes.NOT_FOUND), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)
