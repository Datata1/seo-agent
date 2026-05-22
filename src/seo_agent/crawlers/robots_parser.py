from __future__ import annotations
import httpx
from urllib.parse import urljoin, urlparse
from ..config import HTTP_TIMEOUT, HTTP_HEADERS
from ..models import RobotsTxtResult


async def fetch_robots_txt(base_url: str) -> RobotsTxtResult:
    parsed = urlparse(base_url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    try:
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT, headers=HTTP_HEADERS, follow_redirects=True) as client:
            response = await client.get(robots_url)

        if response.status_code != 200:
            return RobotsTxtResult(
                robots_url=robots_url,
                raw_content="",
                disallowed_paths=[],
                sitemap_urls=[],
                is_accessible=False,
            )

        raw = response.text
        disallowed: list[str] = []
        sitemaps: list[str] = []
        crawl_delay: int | None = None
        current_agent_matches = False

        for line in raw.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            key, _, value = line.partition(":")
            key = key.strip().lower()
            value = value.strip()

            if key == "user-agent":
                current_agent_matches = value in ("*", "googlebot")
            elif key == "disallow" and current_agent_matches and value:
                disallowed.append(value)
            elif key == "crawl-delay" and current_agent_matches:
                try:
                    crawl_delay = int(value)
                except ValueError:
                    pass
            elif key == "sitemap" and value:
                sitemaps.append(value)

        return RobotsTxtResult(
            robots_url=robots_url,
            raw_content=raw,
            disallowed_paths=disallowed,
            sitemap_urls=sitemaps,
            crawl_delay=crawl_delay,
            is_accessible=True,
        )

    except Exception as e:
        return RobotsTxtResult(
            robots_url=robots_url,
            raw_content=f"Fehler: {e}",
            disallowed_paths=[],
            sitemap_urls=[],
            is_accessible=False,
        )
