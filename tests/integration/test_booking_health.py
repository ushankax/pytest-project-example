import allure
import httpx
import pytest

from test_framework.assertions import assert_deep_equal
from tests.integration.base import BaseApiTest

pytestmark = [pytest.mark.booking]


@allure.feature("Booking")
class TestBookingHealth(BaseApiTest):
    @allure.story("Health check")
    @allure.title("Booking service is healthy")
    def test_booking_service_is_healthy(self, backend_client: httpx.Client):
        with allure.step("Request the Booking service health status"):
            response = backend_client.get("/booking/actuator/health")

        with allure.step("Check that the Booking service is healthy"):
            response.raise_for_status()
            actual = response.json()
            assert_deep_equal({"status": "UP"}, actual, ignore_order=True)
