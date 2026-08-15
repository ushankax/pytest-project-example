import allure
import httpx
from deepdiff import DeepDiff


@allure.epic("Restful Booker Platform")
@allure.feature("Booking")
@allure.story("Health check")
@allure.title("Booking service is healthy")
def test_booking_service_is_healthy(backend_client: httpx.Client) -> None:
    with allure.step("Request the Booking service health status"):
        response = backend_client.get("/booking/actuator/health")

    with allure.step("Check that the Booking service is healthy"):
        response.raise_for_status()
        actual = response.json()
        assert not DeepDiff({"status": "UP"}, actual, ignore_order=True)
