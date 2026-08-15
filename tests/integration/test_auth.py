import allure
import httpx
import pytest

from test_framework.assertions import assert_deep_equal
from test_framework.config import BackendConfig
from tests.integration.base import BaseApiTest

pytestmark = [pytest.mark.auth]


@allure.feature("Authentication")
class TestAuthentication(BaseApiTest):
    @allure.story("Login")
    @allure.title("Login returns an authentication token")
    def test_login_returns_token_cookie(
        self,
        auth_client: httpx.Client,
        backend_config: BackendConfig,
    ) -> None:
        with allure.step("Send valid credentials"):
            response = auth_client.post(
                "/auth/login",
                json={
                    "username": backend_config.username,
                    "password": backend_config.password,
                },
            )

        with allure.step("Check that the token cookie is returned"):
            actual = {
                "status_code": response.status_code,
                "content": response.content,
                "cookie_names": set(response.cookies.keys()),
            }
            expected = {
                "status_code": int(httpx.codes.OK),
                "content": b"",
                "cookie_names": {"token"},
            }

            assert_deep_equal(expected, actual)
            assert response.cookies["token"]

    @allure.story("Login")
    @allure.title("Login rejects an incorrect password")
    def test_login_rejects_wrong_password(
        self,
        auth_client: httpx.Client,
        backend_config: BackendConfig,
    ) -> None:
        with allure.step("Prepare credentials with an incorrect password"):
            credentials = {
                "username": backend_config.username,
                "password": "wrong-password",
            }

        _assert_login_rejected(auth_client, credentials)

    @pytest.mark.parametrize("missing_field", ["username", "password"])
    @allure.story("Login validation")
    @allure.title("Login requires the {missing_field} field")
    def test_login_requires_credentials(
        self,
        auth_client: httpx.Client,
        backend_config: BackendConfig,
        missing_field: str,
    ) -> None:
        with allure.step(f"Prepare credentials without {missing_field}"):
            credentials = {
                "username": backend_config.username,
                "password": backend_config.password,
            }
            credentials.pop(missing_field)

        _assert_login_rejected(auth_client, credentials)


def _assert_login_rejected(
    auth_client: httpx.Client,
    credentials: dict[str, str],
) -> None:
    with allure.step("Send invalid credentials"):
        response = auth_client.post("/auth/login", json=credentials)

    with allure.step("Check that authentication is rejected"):
        actual = {
            "status_code": response.status_code,
            "content": response.content,
            "cookies": dict(response.cookies),
        }
        expected = {
            "status_code": int(httpx.codes.FORBIDDEN),
            "content": b"",
            "cookies": {},
        }

        assert_deep_equal(expected, actual)
