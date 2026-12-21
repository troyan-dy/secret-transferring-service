from typing import Optional

from pydantic import AliasChoices, BaseModel, Field, field_validator
from pydantic_settings import BaseSettings

MAX_EXPIRE = 10000
MAX_MESSAGE_LENGTH = 10000
MIN_PASSWORD_LENGTH = 5
MAX_PASSWORD_LENGTH = 12


def validate_password_value(password: str) -> str:
    if not (MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH):
        raise ValueError(
            f"Value must be between {MIN_PASSWORD_LENGTH} and {MAX_PASSWORD_LENGTH} characters",
        )
    if not (password.isascii() and password.isdigit()):
        raise ValueError("Value must be a valid string of digits, like 04123")
    return password


class Settings(BaseSettings):
    redis_dsn: str = Field(
        default="redis://redis",
        validation_alias=AliasChoices("REDIS_DSN", "STACKHERO_REDIS_URL_TLS"),
    )


class CreateSecretRequest(BaseModel):
    expire: int = Field(..., ge=10, le=MAX_EXPIRE)
    message: str = Field(..., min_length=1, max_length=MAX_MESSAGE_LENGTH)
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: str) -> str:
        return validate_password_value(password)


class CreateSecretResponse(BaseModel):
    expire: int
    token: str


class CheckSecretRequest(BaseModel):
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: str) -> str:
        return validate_password_value(password)


class CheckSecretResponse(BaseModel):
    message: Optional[str] = None
    success: bool = True
