from collections.abc import AsyncGenerator
from functools import partial
from typing import Optional

import fastapi
import httpx
import pytest_asyncio

from secret_transferring_service import app as app_module
from secret_transferring_service.redis_state import get_redis_from_app


class FakeRedis:
    """In-memory async Redis stub for unit tests."""

    def __init__(self) -> None:
        self.storage: dict[str, str] = {}
        self.expirations: dict[str, Optional[int]] = {}

    async def set(
        self,
        key: str,
        secret_value: str,
        ex: Optional[int] = None,
    ) -> bool:
        self.storage[key] = secret_value
        self.expirations[key] = ex
        return True

    async def getdel(self, key: str) -> Optional[str]:
        return self.storage.pop(key, None)


async def _provide_fake_redis(redis: FakeRedis) -> FakeRedis:
    return redis


@pytest_asyncio.fixture
async def fake_redis() -> FakeRedis:
    return FakeRedis()


@pytest_asyncio.fixture
async def test_app(fake_redis: FakeRedis) -> fastapi.FastAPI:
    application = app_module.create_app()
    application.dependency_overrides[get_redis_from_app] = partial(
        _provide_fake_redis,
        fake_redis,
    )
    return application


@pytest_asyncio.fixture
async def client(test_app: fastapi.FastAPI) -> AsyncGenerator[httpx.AsyncClient, None]:
    transport = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as async_client:
        yield async_client
