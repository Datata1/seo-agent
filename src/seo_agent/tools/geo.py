from __future__ import annotations
from bs4 import BeautifulSoup
from ..models import ContentResult
from ..analyzers.content_analyzer import analyze_geo, analyze_eeat
from .http_tools import fetch_page


async def analyze_geo_readiness(url: str) -> dict:
    page = await fetch_page(url)
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(page.html, "lxml")

    geo = analyze_geo(soup)
    eeat = analyze_eeat(soup, page.html)

    return {
        "url": url,
        "geo_readiness": geo.model_dump(),
        "eeat_for_ai": {
            "has_author": eeat.has_author_name,
            "has_date": eeat.has_publication_date,
            "sources_cited": eeat.sources_cited,
            "has_impressum": eeat.has_impressum,
        },
        "ai_readability_score": _score_ai_readability(geo, eeat),
        "recommendations": _geo_recommendations(geo, eeat),
    }


def _score_ai_readability(geo, eeat) -> int:
    score = 0
    if geo.has_summary_at_top:
        score += 20
    if geo.has_numbered_lists:
        score += 10
    if geo.has_faq_section:
        score += 15
    if geo.has_table:
        score += 10
    if geo.citable_statement_count > 5:
        score += 15
    if eeat.has_author_name:
        score += 10
    if eeat.has_publication_date:
        score += 10
    if eeat.sources_cited:
        score += 10
    return min(score, 100)


def _geo_recommendations(geo, eeat) -> list[str]:
    recs = []
    if not geo.has_summary_at_top:
        recs.append("Kurze Zusammenfassung oder TL;DR-Abschnitt am Seitenanfang hinzufügen.")
    if not geo.has_faq_section:
        recs.append("FAQ-Bereich mit häufigen Nutzerfragen ergänzen (fördert Featured Snippets und AI-Zitate).")
    if not geo.has_numbered_lists:
        recs.append("Nummerierte Listen für Schritt-für-Schritt-Anleitungen verwenden.")
    if not geo.has_table:
        recs.append("Vergleichstabellen oder Übersichtstabellen einsetzen.")
    if geo.citable_statement_count < 5:
        recs.append("Mehr klare, prägnante Aussagen formulieren, die KI-Systeme direkt zitieren können.")
    if not eeat.has_author_name:
        recs.append("Autorenangabe mit Namen und Kurzbiografie hinzufügen (E-E-A-T Signal).")
    if not eeat.sources_cited:
        recs.append("Externe Quellen und Studien verlinken und zitieren.")
    if not eeat.has_impressum:
        recs.append("Impressum/Über-uns-Link im Footer sicherstellen.")
    return recs
