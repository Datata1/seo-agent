from __future__ import annotations
import httpx
from urllib.parse import urlparse
from ..models import RedirectChainResult
from ..config import HTTP_TIMEOUT, HTTP_HEADERS


async def analyze_redirects(url: str) -> RedirectChainResult:
    parsed = urlparse(url)
    # Start from bare http:// non-www to capture the full canonical redirect chain
    netloc_base = parsed.netloc.removeprefix("www.")
    start_url = f"http://{netloc_base}/"

    chain: list[dict] = []
    visited: set[str] = set()
    issues: list[str] = []
    current_url = start_url

    async with httpx.AsyncClient(
        timeout=HTTP_TIMEOUT, headers=HTTP_HEADERS, follow_redirects=False
    ) as client:
        for _ in range(10):
            if current_url in visited:
                issues.append(f"Redirect-Loop erkannt bei: {current_url}")
                break
            visited.add(current_url)

            try:
                r = await client.head(current_url)
            except Exception as exc:
                issues.append(f"Verbindungsfehler bei {current_url}: {exc}")
                break

            chain.append({"url": current_url, "status": r.status_code})

            if r.status_code not in (301, 302, 303, 307, 308):
                break

            location = r.headers.get("location", "").strip()
            if not location:
                break
            if location.startswith("/"):
                p = urlparse(current_url)
                location = f"{p.scheme}://{p.netloc}{location}"

            current_url = location

    final_url = chain[-1]["url"] if chain else start_url
    chain_length = max(0, len(chain) - 1)

    has_http_to_https = any(
        chain[i]["url"].startswith("http://") and chain[i + 1]["url"].startswith("https://")
        for i in range(len(chain) - 1)
    )

    start_netloc = urlparse(start_url).netloc
    final_netloc = urlparse(final_url).netloc
    has_www_to_nonwww: bool | None = None
    has_nonwww_to_www: bool | None = None

    if start_netloc.startswith("www.") and not final_netloc.startswith("www."):
        has_www_to_nonwww = True
    elif not start_netloc.startswith("www.") and final_netloc.startswith("www."):
        has_nonwww_to_www = True

    has_redirect_loop = any("Redirect-Loop" in i for i in issues)

    if chain and chain_length > 2:
        issues.append(
            f"Redirect-Kette zu lang: {chain_length} Hops (max. 2 empfohlen; jeder Hop kostet ~300 ms)"
        )
    if chain and not has_http_to_https:
        issues.append(
            "HTTP leitet nicht auf HTTPS um — Nutzer über http:// werden nicht gesichert weitergeleitet"
        )

    final_status = chain[-1]["status"] if chain else 0
    if final_status not in (200, 0):
        issues.append(f"Finale URL gibt HTTP {final_status} zurück (erwartet: 200)")

    return RedirectChainResult(
        start_url=start_url,
        final_url=final_url,
        chain=chain,
        chain_length=chain_length,
        has_http_to_https=has_http_to_https,
        has_www_to_nonwww=has_www_to_nonwww,
        has_nonwww_to_www=has_nonwww_to_www,
        has_redirect_loop=has_redirect_loop,
        issues=issues,
    )
