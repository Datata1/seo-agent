from __future__ import annotations
import asyncio
import json
from fastmcp import FastMCP
from .tools.http_tools import fetch_page as _fetch_page, check_http_status as _check_http_status
from .tools.technical import (
    fetch_robots_txt as _fetch_robots_txt,
    fetch_sitemap as _fetch_sitemap,
    run_pagespeed as _run_pagespeed,
    check_indexation as _check_indexation,
)
from .tools.onpage import analyze_onpage as _analyze_onpage
from .tools.content import analyze_content as _analyze_content
from .tools.geo import analyze_geo_readiness as _analyze_geo_readiness
from .tools.internal_links import crawl_internal_links as _crawl_internal_links
from .tools.images import audit_images as _audit_images
from .tools.structured_data import extract_structured_data as _extract_structured_data
from .tools.international import analyze_international as _analyze_international
from .tools.offpage import analyze_offpage as _analyze_offpage
from .tools.browser_tools import take_screenshot as _take_screenshot, get_rendered_html as _get_rendered_html
from .tools.report_tools import generate_report as _generate_report
from .tools.security import check_security_headers as _check_security_headers
from .tools.redirects import analyze_redirects as _analyze_redirects
from .tools.mobile import analyze_mobile as _analyze_mobile

mcp = FastMCP(
    name="seo-agent",
    instructions=(
        "SEO-Analyse-Tools für vollständige Website-Audits. "
        "Analysiere systematisch in dieser Reihenfolge: "
        "1) fetch_robots_txt + fetch_sitemap + check_indexation "
        "2) analyze_redirects + check_security_headers "
        "3) run_pagespeed (mobile + desktop) + analyze_mobile "
        "4) analyze_onpage + analyze_content + analyze_geo_readiness "
        "5) crawl_internal_links "
        "6) audit_images + extract_structured_data + analyze_international "
        "7) analyze_offpage + take_screenshot "
        "8) generate_report mit allen gesammelten Daten — "
        "Schlüssel im data-Dict: robots, sitemap, indexation, redirects, security, "
        "pagespeed_mobile, pagespeed_desktop, mobile, onpage, content, geo, "
        "internal_links, images, structured_data, international, offpage, screenshot"
    ),
)


def _dump(obj) -> str:
    from pydantic import BaseModel
    def _serial(o):
        if isinstance(o, BaseModel):
            return o.model_dump()
        if isinstance(o, list):
            return [_serial(i) for i in o]
        if isinstance(o, dict):
            return {k: _serial(v) for k, v in o.items()}
        return o
    return json.dumps(_serial(obj), ensure_ascii=False, indent=2)


@mcp.tool
async def fetch_page(url: str, rendered: bool = False) -> str:
    """Lädt eine Webseite (HTML, Status-Code, Header, Redirect-Kette). rendered=True nutzt Playwright für JavaScript-Seiten."""
    return _dump(await _fetch_page(url, rendered=rendered))


@mcp.tool
async def check_http_status(urls: list[str]) -> str:
    """Prüft HTTP-Statuscodes für mehrere URLs per HEAD-Request. Erkennt 404, 5xx, Weiterleitungen."""
    return _dump(await _check_http_status(urls))


@mcp.tool
async def fetch_robots_txt(base_url: str) -> str:
    """Lädt und analysiert die robots.txt. Gibt gesperrte Pfade, Sitemap-URLs und Crawl-Delay zurück."""
    return _dump(await _fetch_robots_txt(base_url))


@mcp.tool
async def fetch_sitemap(base_url: str, max_urls: int = 200) -> str:
    """Parst die XML-Sitemap(s) der Website inkl. Sitemap-Index, gzip und rekursiven Sitemaps."""
    return _dump(await _fetch_sitemap(base_url, max_urls=max_urls))


@mcp.tool
async def run_pagespeed(url: str, strategy: str = "mobile") -> str:
    """Google PageSpeed Insights v5: Performance-Score, Core Web Vitals (LCP, CLS, FCP, TTFB), Optimierungspotenziale. strategy: 'mobile' oder 'desktop'."""
    return _dump(await _run_pagespeed(url, strategy=strategy))


@mcp.tool
async def check_indexation(url: str) -> str:
    """Prüft ob eine Seite indexierbar ist: meta robots, X-Robots-Tag, Canonical-Tag, noindex/nofollow."""
    return _dump(await _check_indexation(url))


@mcp.tool
async def analyze_onpage(url: str, rendered: bool = False) -> str:
    """On-Page SEO: Title-Tag (Länge, Optimal?), Meta-Description, H1-H3-Struktur, URL-Tiefe, Wortanzahl, Canonical."""
    return _dump(await _analyze_onpage(url, rendered=rendered))


@mcp.tool
async def analyze_content(url: str, target_keywords: list[str] | None = None) -> str:
    """Content SEO: E-E-A-T-Signale, Wortanzahl, Keyword-Dichte, Duplicate-Content-Fingerprint, GEO-Bereitschaft."""
    return _dump(await _analyze_content(url, target_keywords=target_keywords or []))


@mcp.tool
async def analyze_geo_readiness(url: str) -> str:
    """GEO (Generative Engine Optimization): KI-Lesbarkeits-Score, Zusammenfassungen, FAQ, zitierbare Aussagen, E-E-A-T für KI."""
    return _dump(await _analyze_geo_readiness(url))


@mcp.tool
async def crawl_internal_links(start_url: str, max_pages: int = 50) -> str:
    """BFS-Crawl der internen Links. Findet kaputte Links (404/non-200), Anchor-Texte, Klicktiefe, verwaiste Seiten."""
    result = await _crawl_internal_links(start_url, max_pages=max_pages)
    data = result.model_dump()
    # internal_links can be thousands of objects — clear it to stay within token limits.
    # broken_links is a separate field and is kept intact for the report template.
    data["internal_links"] = []
    return _dump(data)


@mcp.tool
async def audit_images(url: str, check_dimensions: bool = False) -> str:
    """Bild-SEO: Alt-Attribute, WebP-Anteil, Dateinamen, Lazy-Loading. check_dimensions=True lädt Bilder für genaue Größen."""
    return _dump(await _audit_images(url, check_dimensions=check_dimensions))


@mcp.tool
async def extract_structured_data(url: str) -> str:
    """Strukturierte Daten: JSON-LD, Microdata, RDFa, OpenGraph, Twitter Cards, Schema.org-Typen, Rich-Snippet-Berechtigung."""
    return _dump(await _extract_structured_data(url))


@mcp.tool
async def analyze_international(url: str) -> str:
    """Internationale SEO: hreflang-Tags, Domain-Strategie (ccTLD/gTLD/Unterverzeichnis), erkannte Sprache."""
    return _dump(await _analyze_international(url))


@mcp.tool
async def analyze_offpage(url: str) -> str:
    """Off-Page-Signale via Google Trends: Brand-Suchvolumen-Trend. Hinweis: vollständige Backlink-Analyse erfordert kostenpflichtige Tools."""
    return _dump(await _analyze_offpage(url))


@mcp.tool
async def take_screenshot(url: str, output_dir: str = "reports", viewport_width: int = 1280) -> str:
    """Playwright-Screenshot der Seite für visuelle Dokumentation im Bericht."""
    return _dump(await _take_screenshot(url, output_dir=output_dir, viewport_width=viewport_width))


@mcp.tool
async def get_rendered_html(url: str) -> str:
    """Lädt Seite mit Playwright nach JavaScript-Ausführung. Gibt DOM, JS-Fehler, Console-Logs und Ladezeit zurück."""
    return _dump(await _get_rendered_html(url))


@mcp.tool
async def check_security_headers(url: str) -> str:
    """HTTPS-Durchsetzung, HSTS, Content-Security-Policy, X-Frame-Options, Referrer-Policy. Security-Score 0-100."""
    return _dump(await _check_security_headers(url))


@mcp.tool
async def analyze_redirects(url: str) -> str:
    """Redirect-Ketten: HTTP→HTTPS, www/non-www-Kanonisierung, Kettenlänge, Redirect-Loops. Startet immer von http:// ohne www."""
    return _dump(await _analyze_redirects(url))


@mcp.tool
async def analyze_mobile(url: str, output_dir: str = "reports") -> str:
    """Mobile-Friendliness: Viewport-Meta, CSS Media Queries, Tap-Target-Größen, Schriftgrößen, mobiler Playwright-Screenshot (375px)."""
    return _dump(await _analyze_mobile(url, output_dir=output_dir))


@mcp.tool
async def generate_report(analysis_data: dict, target_url: str, output_path: str = "reports") -> str:
    """Generiert den finalen SEO-Bericht als Markdown + HTML + PDF. Muss am Ende mit allen gesammelten Daten aufgerufen werden."""
    return _dump(await _generate_report(
        analysis_data=analysis_data,
        output_format="pdf",
        target_url=target_url,
        output_path=output_path,
    ))


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
