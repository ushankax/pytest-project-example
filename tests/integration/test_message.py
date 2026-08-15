import allure
import httpx
import pytest

from test_framework.assertions import assert_deep_equal
from tests.integration.base import BaseApiTest

pytestmark = [pytest.mark.auth, pytest.mark.message]


@allure.feature("Message")
class TestMessageApi(BaseApiTest):
    @allure.story("Create message")
    @allure.title("User can create a message")
    def test_create_message(
        self,
        created_message: tuple[dict[str, str], dict[str, object]],
    ) -> None:
        payload, actual = created_message

        with allure.step("Check the created message"):
            assert isinstance(actual.get("messageid"), int)
            assert_deep_equal(payload, actual, exclude_paths="root['messageid']")

    @allure.story("Get messages")
    @allure.title("Administrator can find a message in the message list")
    def test_get_messages(
        self,
        message_client: httpx.Client,
        created_message: tuple[dict[str, str], dict[str, object]],
    ) -> None:
        payload, message = created_message

        with allure.step("Request the message list"):
            response = message_client.get("/message/")

        with allure.step("Find and check the created message"):
            response.raise_for_status()
            messages = response.json()["messages"]
            messages_by_id = {item["id"]: item for item in messages}
            actual = messages_by_id.get(message["messageid"])
            expected = {
                "id": message["messageid"],
                "name": payload["name"],
                "subject": payload["subject"],
                "read": False,
            }
            assert_deep_equal(expected, actual)

    @allure.story("Get message")
    @allure.title("Administrator can get a message by ID")
    def test_get_message(
        self,
        message_client: httpx.Client,
        created_message: tuple[dict[str, str], dict[str, object]],
    ) -> None:
        payload, message = created_message

        with allure.step("Request the message by ID"):
            response = message_client.get(f"/message/{message['messageid']}")

        with allure.step("Check the returned message"):
            response.raise_for_status()
            actual = response.json()
            assert actual.get("messageid") == message["messageid"]
            assert_deep_equal(payload, actual, exclude_paths="root['messageid']")

    @allure.story("Delete message")
    @allure.title("Administrator can delete a message")
    def test_delete_message(
        self,
        authorized_message_client: httpx.Client,
        created_message: tuple[dict[str, str], dict[str, object]],
    ) -> None:
        _, message = created_message

        with allure.step("Delete the message"):
            response = authorized_message_client.delete(f"/message/{message['messageid']}")

        with allure.step("Check the deletion response"):
            expected = {"status_code": int(httpx.codes.ACCEPTED), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)

    @allure.story("Message authorization")
    @allure.title("Anonymous user cannot delete a message")
    def test_delete_message_requires_authentication(
        self,
        message_client: httpx.Client,
        created_message: tuple[dict[str, str], dict[str, object]],
    ) -> None:
        _, message = created_message
        message_path = f"/message/{message['messageid']}"

        with allure.step("Delete the message without an authentication token"):
            response = message_client.delete(message_path)

        with allure.step("Check that access is forbidden"):
            assert_deep_equal(
                {"status_code": int(httpx.codes.FORBIDDEN), "content": b""},
                {"status_code": response.status_code, "content": response.content},
            )

        with allure.step("Check that the message was not deleted"):
            response = message_client.get(message_path)
            response.raise_for_status()

    @pytest.mark.parametrize(
        "missing_field",
        ["name", "email", "phone", "subject", "description"],
    )
    @allure.story("Message validation")
    @allure.title("Message creation requires the {missing_field} field")
    def test_create_message_requires_mandatory_fields(
        self,
        message_client: httpx.Client,
        message_payload: dict[str, str],
        missing_field: str,
    ) -> None:
        with allure.step(f"Prepare a message without {missing_field}"):
            invalid_payload = message_payload.copy()
            invalid_payload.pop(missing_field)

        with allure.step("Create the message"):
            response = message_client.post("/message/", json=invalid_payload)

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

    @pytest.mark.xfail(reason="Backend returns 500 instead of 404 for a missing message")
    @allure.story("Missing message")
    @allure.title("User gets not found for a deleted message")
    def test_get_deleted_message_returns_not_found(
        self,
        message_client: httpx.Client,
        deleted_message: tuple[dict[str, str], dict[str, object]],
    ) -> None:
        _, message = deleted_message

        with allure.step("Request the deleted message"):
            response = message_client.get(f"/message/{message['messageid']}")

        with allure.step("Check that the message is not found"):
            expected = {"status_code": int(httpx.codes.NOT_FOUND), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)

    @allure.story("Missing message")
    @allure.title("Administrator cannot delete an already deleted message")
    def test_delete_deleted_message_returns_not_found(
        self,
        authorized_message_client: httpx.Client,
        deleted_message: tuple[dict[str, str], dict[str, object]],
    ) -> None:
        _, message = deleted_message

        with allure.step("Delete the message again"):
            response = authorized_message_client.delete(f"/message/{message['messageid']}")

        with allure.step("Check that the message is not found"):
            expected = {"status_code": int(httpx.codes.NOT_FOUND), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)
