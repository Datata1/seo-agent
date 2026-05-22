from __future__ import annotations
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from ..crawlers.robots_parser import fetch_robots_txt as _fetch_robots
from ..crawlers.sitemap_parser import fetch_sitemap as _fetch_sitemap
from ..analyzers.pagespeed import run_pagespeed as _run_pagespeed
from ..models import RobotsTxtResult, SitemapResult, PageSpeedResult, IndexationResult
from .http_tools import fetch_page


async def fetch_robots_txt(base_url: str) -> RobotsTxtResult:
    return await _fetch_robots(base_url)


async def fetch_sitemap(base_url: str, max_urls: int = 200) -> SitemapResult:
    return await _fetch_sitemap(base_url, max_urls)


async def run_pagespeed(url: str, strategy: str = "mobile") -> PageSpeedResult:
    return await _run_pagespeed(url, strategy)


async def check_indexation(url: str) -> IndexationResult:
    page = await fetch_page(url)
    soup = BeautifulSoup(page.html, "lxml")

    meta_robots: str | None = None
    tag = soup.find("meta", attrs={"name": lambda n: n and n.lower() == "robots"})
    if tag:
        meta_robots = tag.get("content", "")

    x_robots = page.headers.get("x-robots-tag") or page.headers.get("X-Robots-Tag")

    canonical_url: str | None = None
    link_tag = soup.find("link", rel=lambda r: r and "canonical" in r)
    if link_tag:
        canonical_url = link_tag.get("href")

    combined = ((meta_robots or "") + " " + (x_robots or "")).lower()
    is_noindex = "noindex" in combined
    is_nofollow = "nofollow" in combined

    return IndexationResult(
        url=url,
        meta_robots=meta_robots,
        x_robots_tag=x_robots,
        canonical_url=canonical_url,
        is_noindex=is_noindex,
        is_nofollow=is_nofollow,
    )
