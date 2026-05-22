from __future__ import annotations
from urllib.parse import urlparse
import tldextract
from bs4 import BeautifulSoup
from langdetect import detect as _detect_lang
from ..models import InternationalResult, HreflangTag
from .http_tools import fetch_page

_COUNTRY_CODES = {
    "de", "at", "ch", "us", "gb", "fr", "es", "it", "nl", "pl", "cz", "sk",
    "hu", "ro", "bg", "hr", "si", "rs", "ba", "me", "mk", "al", "gr", "pt",
    "se", "no", "dk", "fi", "ee", "lv", "lt", "be", "lu", "ie", "is",
}

_LANG_CODES = {
    "de", "en", "fr", "es", "it", "nl", "pl", "cs", "sk", "hu", "pt", "sv",
    "no", "da", "fi", "et", "lv", "lt", "ro", "bg", "hr", "sl", "el",
}


async def analyze_international(url: str) -> InternationalResult:
    page = await fetch_page(url)
    soup = BeautifulSoup(page.html, "lxml")

    # hreflang tags
    hreflang_tags: list[HreflangTag] = []
    for link in soup.find_all("link", rel=lambda r: r and "alternate" in r):
        hreflang = link.get("hreflang")
        if hreflang:
            href = link.get("href", "")
            hreflang_tags.append(HreflangTag(
                lang=hreflang,
                href=href,
                is_self_referencing=(href == url),
            ))

    # Domain analysis
    parsed = urlparse(url)
    ext = tldextract.extract(url)

    ccTLDs = {
        "de", "at", "ch", "fr", "es", "it", "nl", "pl", "uk", "us", "jp",
        "cn", "ru", "br", "au", "ca", "in", "kr", "se", "no", "dk", "fi",
    }
    tld = ext.suffix or ""
    is_cctld = tld in ccTLDs
    has_subdir = any(p in _LANG_CODES or p in _COUNTRY_CODES for p in parsed.path.split("/") if p)
    is_subdomain = bool(ext.subdomain) and ext.subdomain not in ("www", "")

    if is_cctld:
        domain_type = "ccTLD"
    elif has_subdir:
        domain_type = "gTLD mit Sprachverzeichnis"
    elif is_subdomain:
        domain_type = "Subdomain"
    else:
        domain_type = "gTLD"

    # Language detection
    text = soup.get_text(" ", strip=True)[:1000]
    try:
        detected_lang = _detect_lang(text) if text else ""
    except Exception:
        detected_lang = ""

    lang_in_path = any(p in _LANG_CODES for p in parsed.path.split("/") if p)
    country_in_path = any(p in _COUNTRY_CODES for p in parsed.path.split("/") if p)

    return InternationalResult(
        url=url,
        hreflang_tags=hreflang_tags,
        has_hreflang=bool(hreflang_tags),
        detected_language=detected_lang,
        domain_type=domain_type,
        tld=tld,
        registered_domain=ext.registered_domain,
        language_in_url_path=lang_in_path,
        country_in_url_path=country_in_path,
    )
