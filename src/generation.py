from gotenberg_api import GotenbergServerError, ScreenshotHTMLRequest
from html_page_generator import AsyncPageGenerator

from minio import upload_html, upload_prompt_and_title, upload_screenshot
from settings import Settings


async def generate_screenshot(
    client,
    html: str,
    width: int,
    screenshot_format: str,
    wait_delay: int,
) -> bytes:
    request = ScreenshotHTMLRequest(
        index_html=html,
        width=width,
        format=screenshot_format,
        wait_delay=wait_delay,
    )
    try:
        screenshot_bytes = await request.asend(client)
    except GotenbergServerError:
        screenshot_bytes = None
    return screenshot_bytes


async def generate_and_upload(
    site_id: int,
    prompt: str,
    settings: Settings,
    client,
    gotenberg_client,
):
    generator = AsyncPageGenerator(debug_mode=settings.debug)

    async for chunk in generator(prompt):
        yield chunk

    bucket = settings.minio.bucket
    gotenberg = settings.gotenberg
    screenshot_format = gotenberg.screenshot_format
    title = generator.html_page.title
    screenshot = await generate_screenshot(
        gotenberg_client,
        generator.html_page.html_code,
        gotenberg.screenshot_width,
        screenshot_format,
        gotenberg.wait_delay,
    )

    await upload_prompt_and_title(
        client,
        bucket,
        site_id,
        prompt,
        title,
    )
    if screenshot is not None:
        await upload_screenshot(client, bucket, site_id, screenshot, screenshot_format)
    await upload_html(client, bucket, site_id, generator.html_page.html_code)
