from __future__ import annotations
import time
from pathlib import Path
from playwright.async_api import async_playwright
from ..config import PLAYWRIGHT_HEADLESS, PLAYWRIGHT_TIMEOUT_MS
from ..models import FetchPageResult, ScreenshotResult, RenderedHtmlResult


async def _fetch_rendered(url: str) -> FetchPageResult:
    result = await get_rendered_html(url)
    return FetchPageResult(
        url=url,
        final_url=url,
        status_code=200,
        html=result.html,
        headers={},
        load_time_ms=result.load_time_ms,
    )


async def get_rendered_html(url: str) -> RenderedHtmlResult:
    js_errors: list[str] = []
    console_logs: list[str] = []
    start = time.monotonic()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=PLAYWRIGHT_HEADLESS)
        page = await browser.new_page()

        page.on("pageerror", lambda e: js_errors.append(str(e)))
        page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))

        try:
            await page.goto(url, wait_until="networkidle", timeout=PLAYWRIGHT_TIMEOUT_MS)
        except Exception:
            await page.goto(url, wait_until="domcontentloaded", timeout=PLAYWRIGHT_TIMEOUT_MS)

        html = await page.content()
        load_ms = int((time.monotonic() - start) * 1000)
        await browser.close()

    return RenderedHtmlResult(
        url=url,
        html=html,
        js_errors=js_errors[:20],
        console_logs=console_logs[:20],
        load_time_ms=load_ms,
    )


async def take_screenshot(
    url: str,
    output_dir: str = "reports",
    viewport_width: int = 1280,
    viewport_height: int = 900,
) -> ScreenshotResult:
    from urllib.parse import urlparse
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    safe_name = urlparse(url).netloc.replace(".", "_").replace(":", "_")
    screenshot_path = str(out / f"screenshot_{safe_name}.png")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=PLAYWRIGHT_HEADLESS)
        page = await browser.new_page(viewport={"width": viewport_width, "height": viewport_height})

        try:
            await page.goto(url, wait_until="networkidle", timeout=PLAYWRIGHT_TIMEOUT_MS)
        except Exception:
            await page.goto(url, wait_until="domcontentloaded", timeout=PLAYWRIGHT_TIMEOUT_MS)

        title = await page.title()
        await page.screenshot(path=screenshot_path, full_page=False)
        await browser.close()

    return ScreenshotResult(
        url=url,
        screenshot_path=screenshot_path,
        viewport_width=viewport_width,
        viewport_height=viewport_height,
        page_title=title,
    )
