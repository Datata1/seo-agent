from __future__ import annotations
import hashlib
from bs4 import BeautifulSoup
from ..models import ContentResult
from ..analyzers.content_analyzer import analyze_eeat, analyze_geo, compute_keyword_density, text_to_html_ratio
from .http_tools import fetch_page


async def analyze_content(url: str, target_keywords: list[str] | None = None) -> ContentResult:
    page = await fetch_page(url)
    soup = BeautifulSoup(page.html, "lxml")

    for tag in soup(["script", "style", "noscript", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(" ", strip=True)
    words = text.split()
    word_count = len(words)
    reading_time = round(word_count / 200, 1)

    paragraphs = [p.get_text(strip=True) for p in soup.find_all("p") if p.get_text(strip=True)]
    paragraph_count = len(paragraphs)

    # Keyword density over all words + optionally highlight target keywords
    density = compute_keyword_density(text)
    if target_keywords:
        for kw in target_keywords:
            kw_lower = kw.lower()
            kw_count = text.lower().count(kw_lower)
            if kw_count > 0:
                density[kw_lower] = round(kw_count / max(word_count, 1) * 100, 2)

    fingerprint = hashlib.md5(text[:2000].encode("utf-8", errors="ignore")).hexdigest()

    eeat = analyze_eeat(soup, page.html)
    geo = analyze_geo(soup)
    ratio = text_to_html_ratio(page.html, text)

    has_structured_headings = bool(soup.find("h2") or soup.find("h3"))

    return ContentResult(
        url=url,
        word_count=word_count,
        paragraph_count=paragraph_count,
        reading_time_minutes=reading_time,
        keyword_density=density,
        duplicate_fingerprint=fingerprint,
        eeat=eeat,
        geo=geo,
        has_structured_headings=has_structured_headings,
        text_to_html_ratio=ratio,
    )
