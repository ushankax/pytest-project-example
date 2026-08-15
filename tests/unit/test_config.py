from test_framework.config import BackendConfig, FrontendConfig


def test_backend_config() -> None:
    config = BackendConfig()

    assert config.base_url == "http://localhost:3000"


def test_frontend_config() -> None:
    config = FrontendConfig()

    assert config.base_url == "http://localhost:3003"
