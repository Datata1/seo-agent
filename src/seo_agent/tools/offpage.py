from __future__ import annotations
import tldextract
from ..models import OffPageResult


async def analyze_offpage(url: str) -> OffPageResult:
    ext = tldextract.extract(url)
    # Normalize domain to human-readable brand query: "hsc-wels" → "HSC Wels"
    brand = ext.domain.replace("-", " ").replace("_", " ").title()

    trend_data: list[dict] = []
    trend_summary = ""

    try:
        from pytrends.request import TrendReq
        pytrends = TrendReq(hl="de-DE", tz=60, timeout=(10, 25))
        pytrends.build_payload([brand], cat=0, timeframe="today 12-m", geo="DE")
        df = pytrends.interest_over_time()

        # Fallback: try raw domain name if title-case query returns no data
        if (df.empty or brand not in df.columns) and brand != ext.domain:
            pytrends.build_payload([ext.domain], cat=0, timeframe="today 12-m", geo="DE")
            df = pytrends.interest_over_time()
            if not df.empty and ext.domain in df.columns:
                brand = ext.domain

        if not df.empty and brand in df.columns:
            series = df[brand]
            trend_data = [
                {"date": str(idx.date()), "value": int(v)}
                for idx, v in series.items()
            ]
            avg = series.mean()
            recent = series.iloc[-4:].mean() if len(series) >= 4 else series.mean()
            direction = "steigend" if recent > avg * 1.05 else ("fallend" if recent < avg * 0.95 else "stabil")
            trend_summary = (
                f"Suchvolumen-Trend für '{brand}' in Deutschland (letztes Jahr): "
                f"Ø {avg:.0f}/100. Aktueller Trend: {direction}."
            )
    except Exception as e:
        trend_summary = f"Google Trends Daten konnten nicht abgerufen werden: {e}"

    return OffPageResult(
        brand_query=brand,
        trend_data=trend_data,
        trend_summary=trend_summary,
    )
