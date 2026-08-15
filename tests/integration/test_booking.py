import allure
import httpx
import pytest

from test_framework.assertions import assert_deep_equal
from tests.integration.base import BaseApiTest

pytestmark = [pytest.mark.auth, pytest.mark.booking, pytest.mark.room]


@allure.feature("Booking")
class TestBookingApi(BaseApiTest):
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
        authorized_booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, booking = created_booking

        with allure.step("Request the booking by ID"):
            response = authorized_booking_client.get(f"/booking/{booking['bookingid']}")

        with allure.step("Check the returned booking"):
            response.raise_for_status()
            actual = response.json()
            assert actual.get("bookingid") == booking["bookingid"]
            assert_deep_equal(payload, actual, exclude_paths="root['bookingid']")

    @allure.story("Get bookings")
    @allure.title("Administrator can find a booking in the booking list")
    def test_get_bookings(
        self,
        authorized_booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        payload, booking = created_booking

        with allure.step("Request the booking list"):
            response = authorized_booking_client.get("/booking/")

        with allure.step("Find and check the created booking"):
            response.raise_for_status()
            bookings = response.json()["bookings"]
            bookings_by_id = {item["bookingid"]: item for item in bookings}
            actual = bookings_by_id.get(booking["bookingid"])
            assert_deep_equal(payload, actual, exclude_paths="root['bookingid']")

    @allure.story("Update booking")
    @allure.title("Administrator can update a booking")
    def test_update_booking(
        self,
        authorized_booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
        updated_booking_payload: dict[str, object],
    ) -> None:
        _, booking = created_booking

        with allure.step("Update the booking"):
            response = authorized_booking_client.put(
                f"/booking/{booking['bookingid']}",
                json=updated_booking_payload,
            )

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
        authorized_booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        _, booking = created_booking

        with allure.step("Delete the booking"):
            response = authorized_booking_client.delete(f"/booking/{booking['bookingid']}")

        with allure.step("Check the deletion response"):
            expected = {"status_code": int(httpx.codes.ACCEPTED), "content": b""}
            actual = {"status_code": response.status_code, "content": response.content}
            assert_deep_equal(expected, actual)

    @allure.story("Booking authorization")
    @allure.title("Anonymous user cannot get the booking list")
    def test_get_bookings_requires_authentication(self, booking_client: httpx.Client) -> None:
        with allure.step("Request the booking list without an authentication token"):
            response = booking_client.get("/booking/")

        with allure.step("Check that access is forbidden"):
            assert_deep_equal(
                {"status_code": int(httpx.codes.FORBIDDEN), "content": b""},
                {"status_code": response.status_code, "content": response.content},
            )

    @allure.story("Booking authorization")
    @allure.title("Anonymous user cannot get a booking by ID")
    def test_get_booking_requires_authentication(
        self,
        booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        _, booking = created_booking

        with allure.step("Request the booking without an authentication token"):
            response = booking_client.get(f"/booking/{booking['bookingid']}")

        with allure.step("Check that access is forbidden"):
            assert_deep_equal(
                {"status_code": int(httpx.codes.FORBIDDEN), "content": b""},
                {"status_code": response.status_code, "content": response.content},
            )

    @allure.story("Booking authorization")
    @allure.title("Anonymous user cannot update a booking")
    def test_update_booking_requires_authentication(
        self,
        booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
        updated_booking_payload: dict[str, object],
    ) -> None:
        _, booking = created_booking

        with allure.step("Update the booking without an authentication token"):
            response = booking_client.put(
                f"/booking/{booking['bookingid']}",
                json=updated_booking_payload,
            )

        with allure.step("Check that access is forbidden"):
            assert_deep_equal(
                {"status_code": int(httpx.codes.FORBIDDEN), "content": b""},
                {"status_code": response.status_code, "content": response.content},
            )

    @allure.story("Booking authorization")
    @allure.title("Anonymous user cannot delete a booking")
    def test_delete_booking_requires_authentication(
        self,
        booking_client: httpx.Client,
        authorized_booking_client: httpx.Client,
        created_booking: tuple[dict[str, object], dict[str, object]],
    ) -> None:
        _, booking = created_booking
        booking_path = f"/booking/{booking['bookingid']}"

        with allure.step("Delete the booking without an authentication token"):
            response = booking_client.delete(booking_path)

        with allure.step("Check that access is forbidden"):
            assert_deep_equal(
                {"status_code": int(httpx.codes.FORBIDDEN), "content": b""},
                {"status_code": response.status_code, "content": response.content},
            )

        with allure.step("Check that the booking was not deleted"):
            response = authorized_booking_client.get(booking_path)
            response.raise_for_status()
