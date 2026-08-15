import allure
import httpx
import pytest

from test_framework.assertions import assert_deep_equal
from tests.integration.base import BaseApiTest

pytestmark = [pytest.mark.auth, pytest.mark.booking, pytest.mark.room]


@allure.feature("Booking")
class TestBookingCrud(BaseApiTest):
    @allure.story("Create booking")
    @allure.title("User can create a booking")
    def test_create_booking(
        self,
        created_booking: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, actual = created_booking

        with allure.step("Check the created booking"):
            assert isinstance(actual.get("bookingid"), int)
            assert actual["booking"].get("bookingid") == actual["bookingid"]
            assert_deep_equal(payload, actual["booking"], exclude_paths="root['bookingid']")

    @allure.story("Get booking")
    @allure.title("Administrator can get a booking by ID")
    def test_get_booking(
        self,
        booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, booking = created_booking

        with allure.step("Request the booking by ID"):
            response = booking_client.get(f"/booking/{booking['bookingid']}")

        with allure.step("Check the returned booking"):
            response.raise_for_status()
            actual = response.json()
            assert actual.get("bookingid") == booking["bookingid"]
            assert_deep_equal(payload, actual, exclude_paths="root['bookingid']")

    @allure.story("Update booking")
    @allure.title("Administrator can update a booking")
    def test_update_booking(
        self,
        booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
        updated_booking_payload: dict[str, object],
    ) -> None:
        _, booking = created_booking

        with allure.step("Update the booking"):
            response = booking_client.put(f"/booking/{booking['bookingid']}", json=updated_booking_payload)

        with allure.step("Check the updated booking"):
            response.raise_for_status()
            actual = response.json()
            assert actual.get("bookingid") == booking["bookingid"]
            assert actual["booking"].get("bookingid") == booking["bookingid"]
            assert_deep_equal(updated_booking_payload, actual["booking"], exclude_paths="root['bookingid']")

    @allure.story("Delete booking")
    @allure.title("Administrator can delete a booking")
    def test_delete_booking(
        self,
        booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        _, booking = created_booking

        with allure.step("Delete the booking"):
            response = booking_client.delete(f"/booking/{booking['bookingid']}")

        with allure.step("Check the deletion response"):
            expected = {"status_code": int(httpx.codes.ACCEPTED), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)
