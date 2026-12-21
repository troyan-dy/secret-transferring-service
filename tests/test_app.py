from http import HTTPStatus

import httpx
import pytest

VALID_EXPIRE = 120
VALID_PASSWORD = "01234"
WRONG_PASSWORD = "99999"
SECRET_MESSAGE = "top secret message"

CREATE_SECRET_URL = "/create_secret"
EXPIRE_KEY = "expire"
MESSAGE_KEY = "message"
PASSWORD_KEY = "password"
SUCCESS_KEY = "success"


def _secret_payload(
    expire: int = VALID_EXPIRE,
    message: str = SECRET_MESSAGE,
    password: str = VALID_PASSWORD,
) -> dict[str, object]:
    return {
        EXPIRE_KEY: expire,
        MESSAGE_KEY: message,
        PASSWORD_KEY: password,
    }


@pytest.mark.asyncio
async def test_ping(client: httpx.AsyncClient) -> None:
    response = await client.get("/ping")
    assert response.status_code == HTTPStatus.OK
    assert response.text == "pong"


@pytest.mark.asyncio
async def test_create_and_check_secret(client: httpx.AsyncClient) -> None:
    create_response = await client.post(CREATE_SECRET_URL, json=_secret_payload())
    assert create_response.status_code == HTTPStatus.OK
    created = create_response.json()
    assert created[EXPIRE_KEY] == VALID_EXPIRE
    token = created["token"]

    check_response = await client.post(
        f"/check_secret/{token}",
        json={PASSWORD_KEY: VALID_PASSWORD},
    )
    assert check_response.status_code == HTTPStatus.OK
    assert check_response.json() == {MESSAGE_KEY: SECRET_MESSAGE, SUCCESS_KEY: True}


@pytest.mark.asyncio
async def test_secret_deleted_after_first_check(client: httpx.AsyncClient) -> None:
    create_response = await client.post(CREATE_SECRET_URL, json=_secret_payload())
    token = create_response.json()["token"]

    first_check = await client.post(
        f"/check_secret/{token}",
        json={PASSWORD_KEY: VALID_PASSWORD},
    )
    assert first_check.json()[SUCCESS_KEY] is True

    second_check = await client.post(
        f"/check_secret/{token}",
        json={PASSWORD_KEY: VALID_PASSWORD},
    )
    assert second_check.status_code == HTTPStatus.OK
    assert second_check.json() == {MESSAGE_KEY: None, SUCCESS_KEY: False}


@pytest.mark.asyncio
async def test_check_secret_wrong_password(client: httpx.AsyncClient) -> None:
    create_response = await client.post(CREATE_SECRET_URL, json=_secret_payload())
    token = create_response.json()["token"]

    wrong_response = await client.post(
        f"/check_secret/{token}",
        json={PASSWORD_KEY: WRONG_PASSWORD},
    )
    assert wrong_response.status_code == HTTPStatus.OK
    assert wrong_response.json() == {MESSAGE_KEY: None, SUCCESS_KEY: False}

    right_response = await client.post(
        f"/check_secret/{token}",
        json={PASSWORD_KEY: VALID_PASSWORD},
    )
    assert right_response.status_code == HTTPStatus.OK
    assert right_response.json() == {MESSAGE_KEY: SECRET_MESSAGE, SUCCESS_KEY: True}


@pytest.mark.asyncio
async def test_check_secret_unknown_token(client: httpx.AsyncClient) -> None:
    response = await client.post(
        "/check_secret/nonexistent-token",
        json={PASSWORD_KEY: VALID_PASSWORD},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {MESSAGE_KEY: None, SUCCESS_KEY: False}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "payload",
    [
        _secret_payload(password="123"),
        _secret_payload(password="1234567890123"),
        _secret_payload(password="abcde"),
        _secret_payload(expire=5),
        _secret_payload(message=""),
    ],
)
async def test_create_secret_validation_errors(
    client: httpx.AsyncClient,
    payload: dict[str, object],
) -> None:
    response = await client.post(CREATE_SECRET_URL, json=payload)
    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
