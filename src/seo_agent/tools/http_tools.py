from __future__ import annotations
import time
import httpx
from ..config import HTTP_TIMEOUT, HTTP_HEADERS
from ..models import FetchPageResult, HttpStatusResult


async def fetch_page(url: str, rendered: bool = False) -> FetchPageResult:
    if rendered:
        # Playwright path — imported lazily to avoid import at startup
        from .browser_tools import _fetch_rendered
        return await _fetch_rendered(url)

    redirect_chain: list[str] = []
    start = time.monotonic()

    try:
        async with httpx.AsyncClient(
            timeout=HTTP_TIMEOUT,
            headers=HTTP_HEADERS,
            follow_redirects=True,
        ) as client:
            r = await client.get(url)

        # httpx doesn't expose redirect history by default with follow_redirects;
        # reconstruct from response URL
        final_url = str(r.url)
        if final_url != url:
            redirect_chain.append(final_url)

        load_ms = int((time.monotonic() - start) * 1000)

        return FetchPageResult(
            url=url,
            final_url=final_url,
            status_code=r.status_code,
            html=r.text,
            headers=dict(r.headers),
            redirect_chain=redirect_chain,
            load_time_ms=load_ms,
        )
    except Exception as e:
        return FetchPageResult(
            url=url,
            final_url=url,
            status_code=0,
            html=f"<!-- fetch error: {e} -->",
            headers={},
        )


async def check_http_status(urls: list[str]) -> list[HttpStatusResult]:
    results: list[HttpStatusResult] = []
    async with httpx.AsyncClient(
        timeout=HTTP_TIMEOUT,
        headers=HTTP_HEADERS,
        follow_redirects=False,
    ) as client:
        for url in urls:
            try:
                r = await client.head(url)
                redirect_to = r.headers.get("location") if r.status_code in (301, 302, 307, 308) else None
                results.append(HttpStatusResult(url=url, status_code=r.status_code, redirect_to=redirect_to))
            except Exception:
                results.append(HttpStatusResult(url=url, status_code=0))
    return results
