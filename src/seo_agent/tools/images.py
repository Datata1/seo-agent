from __future__ import annotations
import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from ..config import MAX_IMAGES_TO_CHECK
from ..models import ImageInfo, ImagesResult
from ..analyzers.image_analyzer import get_image_dimensions
from .http_tools import fetch_page

# Auto-generated or meaningless alt text patterns
_AUTO_ALT_RE = re.compile(
    r"^(image|img|photo|banner|slider\d*|logo\d*|icon\d*|pic\d*|thumb\d*"
    r"|news[-_]image[-_]item[-_]?\d*|news[-_]img[-_]?\d*"
    r"|bild[-_]?\d*|grafik[-_]?\d*|untitled)$",
    re.IGNORECASE,
)


def _is_decorative(alt: str | None) -> bool:
    return alt == "" or alt is None


async def audit_images(url: str, check_dimensions: bool = False) -> ImagesResult:
    page = await fetch_page(url)
    soup = BeautifulSoup(page.html, "lxml")

    imgs = soup.find_all("img")
    results: list[ImageInfo] = []
    webp_count = 0

    for img_tag in imgs[:MAX_IMAGES_TO_CHECK]:
        src = img_tag.get("src") or img_tag.get("data-src") or img_tag.get("data-lazy-src") or ""
        if not src:
            continue

        # Resolve relative URL
        src = urljoin(url, src)

        alt = img_tag.get("alt")
        has_alt = alt is not None
        alt_is_empty = alt == "" if alt is not None else False

        filename = urlparse(src).path.split("/")[-1]
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        is_webp = ext == "webp"
        if is_webp:
            webp_count += 1

        alt_is_descriptive = bool(
            alt
            and len(alt.strip()) > 5
            and not _AUTO_ALT_RE.match(alt.strip())
        )
        is_lazy = bool(img_tag.get("loading") == "lazy" or img_tag.get("data-src"))

        width: int | None = None
        height: int | None = None
        size_kb: float | None = None

        if check_dimensions and src.startswith("http"):
            width, height, size_kb = await get_image_dimensions(src)

        results.append(ImageInfo(
            src=src,
            alt=alt,
            has_alt=has_alt,
            alt_is_empty=alt_is_empty,
            alt_is_descriptive=alt_is_descriptive,
            format=ext.upper(),
            filename=filename,
            is_webp=is_webp,
            estimated_size_kb=size_kb,
            width=width,
            height=height,
            is_lazy_loaded=is_lazy,
            is_decorative=_is_decorative(alt),
        ))

    missing_alt = sum(1 for i in results if not i.has_alt)
    empty_alt = sum(1 for i in results if i.alt_is_empty)
    webp_pct = round(webp_count / len(results) * 100, 1) if results else 0.0

    return ImagesResult(
        url=url,
        total_images=len(results),
        images_without_alt=missing_alt,
        images_with_empty_alt=empty_alt,
        webp_count=webp_count,
        webp_percentage=webp_pct,
        images=results,
    )
