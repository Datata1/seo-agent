from __future__ import annotations
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from ..models import OnPageResult, TitleInfo, MetaDescriptionInfo
from .http_tools import fetch_page


async def analyze_onpage(url: str, rendered: bool = False) -> OnPageResult:
    page = await fetch_page(url, rendered=rendered)
    soup = BeautifulSoup(page.html, "lxml")

    # Title
    title_tag = soup.find("title")
    title_text = title_tag.get_text(strip=True) if title_tag else ""
    title = TitleInfo(
        text=title_text,
        length=len(title_text),
        is_optimal_length=50 <= len(title_text) <= 60,
    ) if title_text else None

    # Meta description
    meta_tag = soup.find("meta", attrs={"name": lambda n: n and n.lower() == "description"})
    meta_content = meta_tag.get("content", "").strip() if meta_tag else None
    meta_desc = MetaDescriptionInfo(
        text=meta_content,
        length=len(meta_content) if meta_content else 0,
        is_optimal_length=120 <= len(meta_content or "") <= 160,
    ) if meta_content is not None else MetaDescriptionInfo(text=None, length=0, is_optimal_length=False)

    # Headings
    h1 = [h.get_text(strip=True) for h in soup.find_all("h1")]
    h2 = [h.get_text(strip=True) for h in soup.find_all("h2")]
    h3 = [h.get_text(strip=True) for h in soup.find_all("h3")]

    # URL analysis
    parsed = urlparse(url)
    path_parts = [p for p in parsed.path.split("/") if p]
    url_depth = len(path_parts)

    # Word count (visible text)
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    visible_text = soup.get_text(" ", strip=True)
    word_count = len(visible_text.split())

    # Canonical
    canonical_tag = soup.find("link", rel=lambda r: r and "canonical" in r)
    canonical_href = canonical_tag.get("href") if canonical_tag else None
    canonical_is_self = (canonical_href or "").rstrip("/") == url.rstrip("/") if canonical_href else False

    lang = soup.find("html", lang=True)
    lang_attr = lang.get("lang") if lang else None

    return OnPageResult(
        url=url,
        title=title,
        meta_description=meta_desc,
        h1_tags=h1,
        h2_tags=h2,
        h3_tags=h3,
        url_depth=url_depth,
        url_has_params=bool(parsed.query),
        url_slug_words=path_parts,
        word_count=word_count,
        has_canonical=canonical_href is not None,
        canonical_is_self=canonical_is_self,
        lang_attribute=lang_attr,
    )
