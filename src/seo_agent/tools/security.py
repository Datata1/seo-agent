from __future__ import annotations
import httpx
from urllib.parse import urlparse, urlunparse
from ..models import SecurityResult
from ..config import HTTP_TIMEOUT, HTTP_HEADERS


async def check_security_headers(url: str) -> SecurityResult:
    parsed = urlparse(url)
    http_url = urlunparse(parsed._replace(scheme="http"))
    https_url = urlunparse(parsed._replace(scheme="https"))
    is_https = parsed.scheme == "https"

    http_redirects_to_https = False
    resp_headers: dict = {}
    issues: list[str] = []

    async with httpx.AsyncClient(
        timeout=HTTP_TIMEOUT, headers=HTTP_HEADERS, follow_redirects=False
    ) as client:
        try:
            r = await client.head(http_url)
            if r.status_code in (301, 302, 307, 308):
                loc = r.headers.get("location", "")
                http_redirects_to_https = loc.startswith("https://")
        except Exception:
            pass

        try:
            r = await client.head(https_url)
            resp_headers = {k.lower(): v for k, v in r.headers.items()}
        except Exception:
            pass

    hsts = resp_headers.get("strict-transport-security", "")
    hsts_present = bool(hsts)
    hsts_max_age: int | None = None
    if hsts:
        for part in hsts.split(";"):
            part = part.strip()
            if part.lower().startswith("max-age="):
                try:
                    hsts_max_age = int(part.split("=", 1)[1])
                except ValueError:
                    pass

    csp_present = bool(resp_headers.get("content-security-policy"))
    x_frame = resp_headers.get("x-frame-options") or None
    x_cto = "nosniff" in resp_headers.get("x-content-type-options", "").lower()
    ref_policy = resp_headers.get("referrer-policy") or None

    score = 0
    if is_https:
        score += 20
    else:
        issues.append("Seite verwendet kein HTTPS — direkter Ranking-Faktor bei Google")

    if http_redirects_to_https:
        score += 20
    else:
        issues.append("HTTP leitet nicht auf HTTPS um (http:// bleibt ungesichert)")

    if hsts_present:
        score += 20
        if hsts_max_age is not None and hsts_max_age < 31_536_000:
            issues.append(
                f"HSTS max-age zu niedrig: {hsts_max_age:,}s (empfohlen: >= 31.536.000 = 1 Jahr)"
            )
    else:
        issues.append("Strict-Transport-Security (HSTS) fehlt — Browser cachen HTTPS nicht")

    if csp_present:
        score += 20
    else:
        issues.append("Content-Security-Policy fehlt — erhöhtes XSS-Risiko")

    if x_cto:
        score += 10
    else:
        issues.append("X-Content-Type-Options: nosniff fehlt")

    if ref_policy:
        score += 10
    else:
        issues.append("Referrer-Policy fehlt — Referrer-Daten werden uneingeschränkt weitergegeben")

    return SecurityResult(
        url=url,
        is_https=is_https,
        http_redirects_to_https=http_redirects_to_https,
        hsts_present=hsts_present,
        hsts_max_age=hsts_max_age,
        csp_present=csp_present,
        x_frame_options=x_frame,
        x_content_type_options=x_cto,
        referrer_policy=ref_policy,
        security_score=score,
        issues=issues,
    )
