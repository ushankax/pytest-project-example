import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True, slots=True, kw_only=True)
class BaseConfig:
    base_url: str
    timeout: float = 10.0


@dataclass(frozen=True, slots=True, kw_only=True)
class FrontendConfig(BaseConfig):
    base_url: str = "http://localhost:3003"


@dataclass(frozen=True, slots=True, kw_only=True)
class BackendConfig(BaseConfig):
    base_url: str = "http://localhost:3000"
    auth_url: str = "http://localhost:3004"
    room_url: str = "http://localhost:3001"
    message_url: str = "http://localhost:3006"
    username: str = os.getenv("BACKEND_USERNAME", "")
    password: str = os.getenv("BACKEND_PASSWORD", "")
