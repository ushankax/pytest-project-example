import httpx
from deepdiff import DeepDiff


def test_booking_service_is_healthy(backend_client: httpx.Client) -> None:
    response = backend_client.get("/booking/actuator/health")
    response.raise_for_status()
    actual = response.json()
    assert not DeepDiff({"status": "UP"}, actual, ignore_order=True)
