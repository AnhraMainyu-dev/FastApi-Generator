from datetime import datetime

from fastapi import APIRouter, Path, Request
from fastapi.responses import StreamingResponse

from generation import generate_and_upload
from minio import make_download_url, read_text_from_minio
from schemas import CreateSiteRequest, SiteGenerationRequest, SiteResponse, SitesResponse, UserProfile

api_router = APIRouter(prefix="/frontend-api")


mock_user = {
    "email": "example@example.com",
    "isActive": True,
    "profileId": 1,
    "registeredAt": "2025-06-15T18:29:56+00:00",
    "updatedAt": "2025-06-15T18:29:56+00:00",
    "username": "user124",
    "trash_info": "secret_code",
}


@api_router.get("/users/me", response_model=UserProfile)
async def get_current_user():
    profile = UserProfile(**mock_user)
    return profile


@api_router.post("/sites/create", response_model=SiteResponse)
async def create_site(request: CreateSiteRequest):
    request_time = datetime.now()
    return {
        "id": 1,
        "title": request.title or "Новый сайт",
        "urlPath": "",
        "prompt": request.prompt,
        "htmlCodeUrl": None,
        "htmlCodeDownloadUrl": None,
        "screenshotUrl": None,
        "createdAt": request_time,
        "updatedAt": request_time,
    }


@api_router.post("/sites/{site_id}/generate")
async def generate_site(
    request_validated_data: SiteGenerationRequest,
    full_request: Request,
    site_id: int = Path(..., gt=0, description="ID сайта"),
):
    state = full_request.app.state

    return StreamingResponse(
        generate_and_upload(
            site_id,
            request_validated_data.prompt,
            state.settings,
            state.minio_client,
            state.gotenberg_client,
        ),
        media_type="text/html; charset=utf-8",
    )


@api_router.get("/sites/my", response_model=SitesResponse)
async def show_my_sites(
    full_request: Request,
):
    site = await get_site(full_request, 1)
    return {"sites": [site]}


@api_router.get("/sites/{site_id}", response_model=SiteResponse)
async def get_site(
    full_request: Request,
    site_id: int = Path(..., gt=0, description="ID сайта"),
):
    state = full_request.app.state
    client = full_request.app.state.minio_client

    request_time = datetime.now()
    bucket = state.settings.minio.bucket
    endpoint = state.settings.minio.endpoint

    url = f"{endpoint}{bucket}/sites/{site_id}/index_{site_id}.html"
    download_url = make_download_url(url)

    title = await read_text_from_minio(client, bucket, f"{site_id}_title.txt")
    prompt = await read_text_from_minio(client, bucket, f"{site_id}_prompt.txt")
    screenshot_format = state.settings.gotenberg.screenshot_format
    screenshot_url = (
        f"{endpoint}{bucket}/sites/{site_id}/screenshot_{site_id}.{screenshot_format}"
    )

    return {
        "id": site_id,
        "title": title,
        "prompt": prompt,
        "htmlCodeUrl": url,
        "htmlCodeDownloadUrl": download_url,
        "screenshotUrl": screenshot_url,
        "createdAt": request_time,
        "updatedAt": request_time,
    }
