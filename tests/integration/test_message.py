import allure
import httpx
import pytest

from test_framework.assertions import assert_deep_equal
from tests.integration.base import BaseApiTest

pytestmark = [pytest.mark.auth, pytest.mark.message]


@allure.feature("Message")
class TestMessageCrud(BaseApiTest):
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
            actual = next(item for item in messages if item["id"] == message["messageid"])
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
