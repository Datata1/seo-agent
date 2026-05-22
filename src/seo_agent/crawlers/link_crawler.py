from __future__ import annotations
import asyncio
from collections import deque
from urllib.parse import urljoin, urlparse
import httpx
from bs4 import BeautifulSoup
from ..config import HTTP_TIMEOUT, HTTP_HEADERS, MAX_CRAWL_PAGES
from ..models import InternalLink, InternalLinksResult


def _normalize(url: str, base: str) -> str | None:
    """Resolve relative URLs and strip fragments. Returns None for external/non-http URLs."""
    try:
        full = urljoin(base, url).split("#")[0].rstrip("/")
        p = urlparse(full)
        if p.scheme not in ("http", "https"):
            return None
        return full
    except Exception:
        return None


def _same_domain(url: str, origin_netloc: str) -> bool:
    return urlparse(url).netloc == origin_netloc


async def _check_status(client: httpx.AsyncClient, url: str) -> int:
    try:
        r = await client.head(url, follow_redirects=True)
        return r.status_code
    except Exception:
        return 0


async def crawl_internal_links(
    start_url: str,
    max_pages: int = MAX_CRAWL_PAGES,
    respect_robots: bool = True,
) -> InternalLinksResult:
    origin = urlparse(start_url)
    origin_netloc = origin.netloc

    visited: set[str] = set()
    queue: deque[tuple[str, int]] = deque([(start_url, 0)])  # (url, depth)
    all_links: list[InternalLink] = []
    pages_by_depth: dict[int, list[str]] = {}
    broken: list[dict] = []
    max_depth = 0

    async with httpx.AsyncClient(
        timeout=HTTP_TIMEOUT,
        headers=HTTP_HEADERS,
        follow_redirects=True,
        limits=httpx.Limits(max_connections=10),
    ) as client:
        while queue and len(visited) < max_pages:
            current_url, depth = queue.popleft()
            if current_url in visited:
                continue
            visited.add(current_url)

            pages_by_depth.setdefault(depth, []).append(current_url)
            max_depth = max(max_depth, depth)

            try:
                r = await client.get(current_url)
                if r.status_code != 200:
                    broken.append({"url": current_url, "status_code": r.status_code})
                    continue
                html = r.text
            except Exception:
                broken.append({"url": current_url, "status_code": 0})
                continue

            soup = BeautifulSoup(html, "lxml")
            for a_tag in soup.find_all("a", href=True):
                href = a_tag["href"].strip()
                if not href or href.startswith("mailto:") or href.startswith("tel:"):
                    continue
                resolved = _normalize(href, current_url)
                if resolved is None:
                    continue

                anchor = a_tag.get_text(strip=True)[:200]
                is_internal = _same_domain(resolved, origin_netloc)

                if not is_internal:
                    continue

                link = InternalLink(
                    from_url=current_url,
                    to_url=resolved,
                    anchor_text=anchor,
                )
                all_links.append(link)

                if resolved not in visited:
                    queue.append((resolved, depth + 1))

    # Bulk-check broken links (non-200 destinations we found in links)
    destinations = {l.to_url for l in all_links}
    unvisited_destinations = destinations - visited
    if unvisited_destinations:
        tasks = [_check_status(client, u) for u in list(unvisited_destinations)[:50]]
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT, headers=HTTP_HEADERS, follow_redirects=True) as client:
            statuses = await asyncio.gather(*[_check_status(client, u) for u in list(unvisited_destinations)[:50]])
        status_map = dict(zip(list(unvisited_destinations)[:50], statuses))
        for link in all_links:
            sc = status_map.get(link.to_url)
            if sc is not None and sc not in (200, 301, 302):
                link.is_broken = True
                link.status_code = sc
                broken.append({"url": link.to_url, "status_code": sc})

    all_depths = [d for depths in pages_by_depth.values() for _ in depths for d in [list(pages_by_depth.keys())[list(pages_by_depth.values()).index(depths)]]]
    depth_values = []
    for depth, urls in pages_by_depth.items():
        depth_values.extend([depth] * len(urls))
    avg_depth = sum(depth_values) / len(depth_values) if depth_values else 0.0

    unique_dest = len({l.to_url for l in all_links})
    orphan_candidates = [u for u in visited if not any(l.to_url == u for l in all_links)]

    return InternalLinksResult(
        start_url=start_url,
        pages_crawled=len(visited),
        total_internal_links=len(all_links),
        unique_internal_urls=unique_dest,
        internal_links=all_links,
        broken_links=broken,
        orphan_candidates=orphan_candidates,
        max_click_depth=max_depth,
        avg_click_depth=round(avg_depth, 2),
        pages_by_depth={str(k): v for k, v in pages_by_depth.items()},
    )
