from contextlib import asynccontextmanager

import aioboto3
import httpx
from botocore.config import Config
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from html_page_generator import AsyncDeepseekClient, AsyncUnsplashClient

from api import api_router
from settings import Settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    app.state.settings = settings
    minio = settings.minio
    session = aioboto3.Session()

    async with (
        AsyncDeepseekClient.setup(
            settings.deepseek.api_key,
            limits=httpx.Limits(max_connections=settings.deepseek.max_connections),
        ),
        AsyncUnsplashClient.setup(
            settings.unsplash.api_key,
            timeout=settings.unsplash.timeout,
            limits=httpx.Limits(max_connections=settings.unsplash.max_connections),
        ),
        session.client(
            service_name="s3",
            endpoint_url=str(minio.endpoint),
            aws_access_key_id=minio.access_key.get_secret_value(),
            aws_secret_access_key=minio.secret_key.get_secret_value(),
            region_name=minio.region_name,
            config=Config(max_pool_connections=minio.max_connections),
        ) as minio_client,
        httpx.AsyncClient(
            base_url=str(settings.gotenberg.base_url),
            timeout=settings.gotenberg.timeout,
            limits=httpx.Limits(max_connections=settings.gotenberg.max_connections),
        ) as gotenberg_client,
    ):
        app.state.minio_client = minio_client
        app.state.gotenberg_client = gotenberg_client
        yield


app = FastAPI(lifespan=lifespan)


app.include_router(api_router)
app.mount("/", StaticFiles(directory="static", html=True), name="static")
