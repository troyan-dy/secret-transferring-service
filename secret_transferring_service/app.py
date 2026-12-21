import os
from typing import cast
from uuid import uuid4

import uvicorn
from fastapi import APIRouter, Depends, FastAPI
from redis.asyncio import Redis
from starlette.responses import PlainTextResponse

from secret_transferring_service.redis_state import get_redis_from_app, redis_lifespan
from secret_transferring_service.types import (
    CheckSecretRequest,
    CheckSecretResponse,
    CreateSecretRequest,
    CreateSecretResponse,
    Settings,
)
from secret_transferring_service.utils import create_key

DEFAULT_PORT = 5000

api_router = APIRouter()


@api_router.get("/ping")
async def ping() -> PlainTextResponse:
    return PlainTextResponse("pong")


@api_router.post("/create_secret", response_model=CreateSecretResponse)
async def create_secret(
    secret_data: CreateSecretRequest,
    redis: Redis = Depends(get_redis_from_app),
) -> CreateSecretResponse:
    token = str(uuid4())
    key = create_key(password=secret_data.password, token=token)
    await redis.set(key, secret_data.message, ex=secret_data.expire)
    return CreateSecretResponse(token=token, expire=secret_data.expire)


@api_router.post("/check_secret/{token}", response_model=CheckSecretResponse)
async def check_secret(
    token: str,
    secret_data: CheckSecretRequest,
    redis: Redis = Depends(get_redis_from_app),
) -> CheckSecretResponse:
    key = create_key(password=secret_data.password, token=token)
    message = await redis.getdel(key)
    if message is not None:
        # decode_responses=True in the client, so values are str
        return CheckSecretResponse(message=cast(str, message))
    return CheckSecretResponse(success=False)


def create_app() -> FastAPI:
    application = FastAPI(title="secret transferring service", lifespan=redis_lifespan)
    application.include_router(api_router)
    application.state.config = Settings()
    return application


app = create_app()
if __name__ == "__main__":
    port = int(os.environ.get("PORT", DEFAULT_PORT))
    uvicorn.run(app=app, host="0.0.0.0", port=port)
