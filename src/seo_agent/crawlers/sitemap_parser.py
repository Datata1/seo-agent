from __future__ import annotations
import gzip
import io
import httpx
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
from ..config import HTTP_TIMEOUT, HTTP_HEADERS
from ..models import SitemapResult

_NS = {
    "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
    "image": "http://www.google.com/schemas/sitemap-image/1.1",
    "news": "http://www.google.com/schemas/sitemap-news/0.9",
    "video": "http://www.google.com/schemas/sitemap-video/1.1",
}


async def _fetch_raw(client: httpx.AsyncClient, url: str) -> bytes | None:
    try:
        r = await client.get(url)
        if r.status_code != 200:
            return None
        data = r.content
        if url.endswith(".gz") or r.headers.get("content-encoding") == "gzip":
            data = gzip.decompress(data)
        return data
    except Exception:
        return None


async def fetch_sitemap(base_url: str, max_urls: int = 200) -> SitemapResult:
    parsed = urlparse(base_url)
    base = f"{parsed.scheme}://{parsed.netloc}"

    # Try common sitemap locations (ordered by prevalence)
    candidates = [
        f"{base}/sitemap.xml",
        f"{base}/sitemap_index.xml",
        f"{base}/sitemap-index.xml",
        f"{base}/wp-sitemap.xml",
        f"{base}/sitemap/sitemap.xml",
    ]
    collected_urls: list[str] = []
    has_images = has_news = has_video = False
    last_modified: str | None = None
    used_sitemap_url = candidates[0]

    async with httpx.AsyncClient(timeout=HTTP_TIMEOUT, headers=HTTP_HEADERS, follow_redirects=True) as client:
        raw: bytes | None = None
        for candidate in candidates:
            raw = await _fetch_raw(client, candidate)
            if raw:
                used_sitemap_url = candidate
                break

        if raw is None:
            # Last resort: parse homepage HTML for <link rel="sitemap">
            try:
                from bs4 import BeautifulSoup
                r = await client.get(base + "/")
                if r.status_code == 200:
                    soup = BeautifulSoup(r.text, "lxml")
                    link_tag = soup.find("link", rel=lambda v: v and "sitemap" in v)
                    if link_tag and link_tag.get("href"):
                        href = link_tag["href"]
                        if not href.startswith("http"):
                            href = base + href
                        raw = await _fetch_raw(client, href)
                        if raw:
                            used_sitemap_url = href
            except Exception:
                pass

        if raw is None:
            return SitemapResult(
                sitemap_url=used_sitemap_url,
                urls=[],
                total_count=0,
            )

        to_process = [(used_sitemap_url, raw)]

        while to_process and len(collected_urls) < max_urls:
            _url, data = to_process.pop(0)
            try:
                root = ET.fromstring(data)
            except ET.ParseError:
                continue

            tag = root.tag.split("}")[-1] if "}" in root.tag else root.tag

            if tag == "sitemapindex":
                # Sitemap index — fetch child sitemaps
                for loc in root.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
                    child_raw = await _fetch_raw(client, loc.text.strip())
                    if child_raw:
                        to_process.append((loc.text.strip(), child_raw))
            elif tag == "urlset":
                for url_el in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url"):
                    loc = url_el.find("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
                    if loc is not None and loc.text:
                        collected_urls.append(loc.text.strip())
                    lastmod = url_el.find("{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod")
                    if lastmod is not None and lastmod.text and last_modified is None:
                        last_modified = lastmod.text.strip()
                    if url_el.find("{http://www.google.com/schemas/sitemap-image/1.1}image") is not None:
                        has_images = True
                    if url_el.find("{http://www.google.com/schemas/sitemap-news/0.9}news") is not None:
                        has_news = True
                    if url_el.find("{http://www.google.com/schemas/sitemap-video/1.1}video") is not None:
                        has_video = True

    return SitemapResult(
        sitemap_url=used_sitemap_url,
        urls=collected_urls[:max_urls],
        total_count=len(collected_urls),
        has_images=has_images,
        has_news=has_news,
        has_video=has_video,
        last_modified=last_modified,
    )
