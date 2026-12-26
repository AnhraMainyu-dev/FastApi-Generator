from typing import Literal

from pydantic import AnyHttpUrl, BaseModel, Field, PositiveFloat, PositiveInt, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class DeepSeekSettings(BaseModel):
    api_key: SecretStr = Field(..., description="Deepseek API")
    max_connections: PositiveInt = Field(
        default=5, description="Deepseek max connections",
    )


class MinioSettings(BaseModel):
    endpoint: AnyHttpUrl = Field(..., description="Minio endpoint")
    access_key: SecretStr = Field(..., description="Minio access key")
    secret_key: SecretStr = Field(..., description="Minio secret key")
    region_name: str = Field(..., description="Minio region")
    bucket: str = Field(..., description="Minio bucket")
    timeout: int = Field(..., description="Minio timeout")
    reading_timeout: int = Field(..., description="Minio reading timeout")
    max_connections: PositiveInt = Field(default=5, description="Minio max connections")


class UnsplashSettings(BaseModel):
    api_key: SecretStr = Field(..., description="Unsplash API")
    max_connections: PositiveInt = Field(
        default=5, description="Unsplash max connections",
    )
    timeout: int = Field(default=20, description="Unsplash timeout")


class GotenbergSettings(BaseModel):
    base_url: AnyHttpUrl = Field(..., description="Gotenberg API")
    screenshot_width: PositiveInt = Field(..., description="Gotenberg screenshot width")
    screenshot_format: Literal["png", "jpeg", "webp"] = Field(
        ...,
        description="Gotenberg screenshot format",
    )
    wait_delay: PositiveFloat = Field(..., description="Gotenberg wait delay")
    max_connections: PositiveInt = Field(
        default=5, description="Gotenberg max connections",
    )
    timeout: int = Field(default=20, description="Gotenberg timeout")
    animation_timeout: int = Field(..., description="Gotenberg animation timeout")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
    )
    debug: bool = False
    deepseek: DeepSeekSettings
    unsplash: UnsplashSettings
    minio: MinioSettings
    gotenberg: GotenbergSettings
