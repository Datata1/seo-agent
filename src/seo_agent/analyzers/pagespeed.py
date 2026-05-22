from __future__ import annotations
import httpx
from ..config import PAGESPEED_API_URL, PAGESPEED_API_KEY, HTTP_TIMEOUT
from ..models import PageSpeedResult


async def _try_crux(url: str, strategy: str) -> PageSpeedResult | None:
    """Chrome UX Report API fallback — real-user p75 field data, no dedicated key needed."""
    form_factor = "PHONE" if strategy == "mobile" else "DESKTOP"
    body = {"url": url, "formFactor": form_factor}
    crux_url = "https://chromeuxreport.googleapis.com/v1/records:queryRecord"

    for attempt_key in ([None, PAGESPEED_API_KEY] if PAGESPEED_API_KEY else [None]):
        params = {"key": attempt_key} if attempt_key else {}
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                r = await client.post(crux_url, json=body, params=params)
            if r.status_code != 200:
                continue
            metrics = r.json().get("record", {}).get("metrics", {})
        except Exception:
            continue

        def p75(name: str) -> float | None:
            v = metrics.get(name, {}).get("percentiles", {}).get("p75")
            return float(v) if v is not None else None

        lcp = p75("largest_contentful_paint")
        cls = p75("cumulative_layout_shift")
        fcp = p75("first_contentful_paint")
        ttfb = p75("experimental_time_to_first_byte")
        inp = p75("interaction_to_next_paint")

        # Rough performance score from CrUX p75 thresholds (0-100)
        score = 0
        if lcp is not None:
            score += 25 if lcp <= 2500 else (15 if lcp <= 4000 else 0)
        if cls is not None:
            score += 25 if cls <= 0.1 else (15 if cls <= 0.25 else 0)
        if fcp is not None:
            score += 25 if fcp <= 1800 else (15 if fcp <= 3000 else 0)
        if ttfb is not None:
            score += 25 if ttfb <= 800 else (15 if ttfb <= 1800 else 0)

        return PageSpeedResult(
            url=url,
            strategy=strategy,
            performance_score=score,
            fcp_ms=fcp,
            lcp_ms=lcp,
            cls=cls,
            ttfb_ms=ttfb,
            fid_ms=inp,
            data_source="crux",
            diagnostics=[
                {"info": "Daten aus Chrome UX Report (echte Nutzerdaten p75). "
                         "Für Lighthouse-Lab-Daten: PageSpeed Insights API in GCP aktivieren."}
            ],
        )
    return None


async def run_pagespeed(url: str, strategy: str = "mobile") -> PageSpeedResult:
    params: dict = {"url": url, "strategy": strategy}
    if PAGESPEED_API_KEY:
        params["key"] = PAGESPEED_API_KEY

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.get(PAGESPEED_API_URL, params=params)
        data = r.json()
    except Exception as e:
        return PageSpeedResult(url=url, strategy=strategy, performance_score=-1)

    if "error" in data:
        err = data["error"]
        code = err.get("code", 0)
        msg = err.get("message", "Unbekannter Fehler")
        if code == 429:
            note = " Bitte PAGESPEED_API_KEY in .env setzen (kostenlos auf console.cloud.google.com)."
        elif code == 403:
            note = " API ist nicht aktiviert: console.cloud.google.com → APIs & Services → Library → 'PageSpeed Insights API' aktivieren. Auch prüfen: Credentials → API-Key → API-Einschränkungen."
        else:
            note = ""

        # Try CrUX as fallback for real-user field data
        crux = await _try_crux(url, strategy)
        if crux:
            return crux

        return PageSpeedResult(
            url=url,
            strategy=strategy,
            performance_score=-1,
            data_source="unavailable",
            diagnostics=[{"error": f"PageSpeed API Fehler {code}: {msg}{note}"}],
        )

    cats = data.get("lighthouseResult", {}).get("categories", {})
    perf_score = int((cats.get("performance", {}).get("score") or 0) * 100)

    audits = data.get("lighthouseResult", {}).get("audits", {})

    def ms(key: str) -> float | None:
        v = audits.get(key, {}).get("numericValue")
        return round(float(v), 1) if v is not None else None

    def float_val(key: str) -> float | None:
        v = audits.get(key, {}).get("numericValue")
        return round(float(v), 4) if v is not None else None

    opportunities = []
    for audit_id, audit in audits.items():
        if audit.get("details", {}).get("type") == "opportunity" and audit.get("numericValue", 0) > 500:
            opportunities.append({
                "id": audit_id,
                "title": audit.get("title", ""),
                "savings_ms": round(audit.get("numericValue", 0)),
                "score": audit.get("score"),
            })
    opportunities.sort(key=lambda x: -x["savings_ms"])

    return PageSpeedResult(
        url=url,
        strategy=strategy,
        performance_score=perf_score,
        fcp_ms=ms("first-contentful-paint"),
        lcp_ms=ms("largest-contentful-paint"),
        cls=float_val("cumulative-layout-shift"),
        fid_ms=ms("total-blocking-time"),
        ttfb_ms=ms("server-response-time"),
        opportunities=opportunities[:8],
    )
