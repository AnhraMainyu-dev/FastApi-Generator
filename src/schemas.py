from datetime import datetime
from typing import Annotated

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, EmailStr, Field

SiteTitle = Annotated[
    str,
    Field(min_length=3, max_length=100, description="Название сайта"),
]


class UserProfile(BaseModel):
    username: str = Field(..., max_length=254, description="Юзернейм")
    updated_at: datetime = Field(..., alias="updatedAt", description="Дата обновления")
    registered_at: datetime = Field(
        ...,
        alias="registeredAt",
        description="Дата регистрации",
    )
    profile_id: int = Field(..., alias="profileId", description="ID профиля")
    email: EmailStr = Field(..., description="Электронный адрес")
    is_active: bool = Field(..., alias="isActive", description="Статус")

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "email": "example@example.com",
                    "isActive": True,
                    "profileId": 1,
                    "registeredAt": "2025-06-15T18:29:56+00:00",
                    "updatedAt": "2025-06-15T18:29:56+00:00",
                    "username": "user125",
                },
            ],
        },
    )


class CreateSiteRequest(BaseModel):
    title: SiteTitle | None = Field(None, description="Название сайта")
    prompt: str = Field(..., description="Промт для генерации сайта")


class SiteGenerationRequest(BaseModel):
    prompt: str = Field(..., description="Промт для генерации сайта")


class SiteResponse(BaseModel):
    id: int
    title: SiteTitle
    url_path: str = Field("", alias="urlPath")
    html_code_url: AnyHttpUrl | None = Field(alias="htmlCodeUrl")
    html_code_download_url: AnyHttpUrl | None = Field(alias="htmlCodeDownloadUrl")
    screenshot_url: AnyHttpUrl | None = Field(alias="screenshotUrl")
    prompt: str
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")


class SitesResponse(BaseModel):
    sites: list[SiteResponse]
