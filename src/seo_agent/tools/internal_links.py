from __future__ import annotations
from ..crawlers.link_crawler import crawl_internal_links as _crawl
from ..config import MAX_CRAWL_PAGES
from ..models import InternalLinksResult


async def crawl_internal_links(
    start_url: str,
    max_pages: int = MAX_CRAWL_PAGES,
    respect_robots: bool = True,
) -> InternalLinksResult:
    return await _crawl(start_url, max_pages=max_pages, respect_robots=respect_robots)
