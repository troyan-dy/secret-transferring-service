from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import cast

from fastapi import FastAPI, Request
from redis.asyncio import Redis

from secret_transferring_service.types import Settings


async def get_redis_from_app(request: Request) -> Redis:
    return cast(Redis, request.app.state.redis)


def get_cache_backend(config: Settings) -> Redis:
    return Redis.from_url(config.redis_dsn, decode_responses=True)


@asynccontextmanager
async def redis_lifespan(app: FastAPI) -> AsyncIterator[None]:
    redis_client = get_cache_backend(app.state.config)
    app.state.redis = redis_client
    try:
        yield
    finally:
        await redis_client.aclose()
