from __future__ import annotations
import re
from bs4 import BeautifulSoup
from ..models import EEATSignals, GEOReadiness


_AUTHOR_PATTERNS = re.compile(
    r"(autor|author|verfasser|geschrieben\s+von|by\s+|von\s+)", re.IGNORECASE
)
_DATE_PATTERNS = re.compile(
    r"(\d{1,2}\.\s?\w+\s?\d{4}|\d{4}-\d{2}-\d{2}|veröffentlicht|aktualisiert|published|updated)", re.IGNORECASE
)
_SOURCE_PATTERNS = re.compile(r"(quelle|source|studie|laut|gemäß|according\s+to)", re.IGNORECASE)
_ANSWER_PATTERNS = re.compile(
    r"^(ja[,\.]|nein[,\.]|yes[,\.]|no[,\.]|\w+ (ist|sind|bedeutet|bezeichnet|ermöglicht))", re.IGNORECASE
)


def analyze_eeat(soup: BeautifulSoup, html: str) -> EEATSignals:
    text = soup.get_text(" ", strip=True).lower()
    all_links = [a.get("href", "") for a in soup.find_all("a", href=True)]

    has_author = bool(_AUTHOR_PATTERNS.search(text))
    has_bio = bool(soup.find(class_=re.compile(r"author|autor|bio", re.I)))
    has_date = bool(_DATE_PATTERNS.search(text))
    has_sources = bool(_SOURCE_PATTERNS.search(text))

    ext_links = sum(1 for h in all_links if h.startswith("http") and "javascript:" not in h)
    has_about = any("about" in h or "ueber-uns" in h or "über-uns" in h for h in all_links)
    has_contact = any("contact" in h or "kontakt" in h for h in all_links)
    has_impressum = any("impressum" in h or "imprint" in h for h in all_links)

    return EEATSignals(
        has_author_name=has_author,
        has_author_bio=has_bio,
        has_publication_date=has_date,
        has_update_date="aktualisiert" in text or "updated" in text,
        external_links_count=ext_links,
        sources_cited=has_sources,
        has_about_page_link=has_about,
        has_contact_link=has_contact,
        has_impressum=has_impressum,
    )


def analyze_geo(soup: BeautifulSoup) -> GEOReadiness:
    # Check for summary-like section at the top
    first_500 = soup.get_text()[:500]
    has_summary = any(kw in first_500.lower() for kw in ["zusammenfassung", "kurz gesagt", "tldr", "in kürze", "summary"])

    has_ol = bool(soup.find("ol"))
    has_dl = bool(soup.find("dl"))
    has_faq = bool(soup.find(attrs={"class": re.compile(r"faq|FAQ", re.I)})) or \
              bool(soup.find(string=re.compile(r"häufig|faq|frequently", re.I)))
    has_table = bool(soup.find("table"))

    paragraphs = [p.get_text(strip=True) for p in soup.find_all("p") if p.get_text(strip=True)]
    direct_answers = [p[:80] for p in paragraphs if _ANSWER_PATTERNS.match(p)][:5]

    # Count citable statements: short, declarative sentences ending with a period
    citable = sum(
        1 for p in paragraphs
        if 20 < len(p) < 200 and p.endswith(".")
    )

    word_counts = [len(p.split()) for p in paragraphs]
    avg_len = sum(word_counts) / len(word_counts) if word_counts else 0.0

    return GEOReadiness(
        has_summary_at_top=has_summary,
        has_numbered_lists=has_ol,
        has_definition_sections=has_dl,
        has_faq_section=has_faq,
        has_table=has_table,
        direct_answer_patterns=direct_answers,
        citable_statement_count=min(citable, 999),
        avg_paragraph_length_words=round(avg_len, 1),
    )


def compute_keyword_density(text: str, top_n: int = 10) -> dict[str, float]:
    words = re.findall(r"\b[a-zA-ZäöüÄÖÜß]{4,}\b", text.lower())
    if not words:
        return {}
    stopwords = {
        "dass", "eine", "einer", "eines", "einem", "einen", "sind", "wird", "wurde",
        "haben", "hatte", "kann", "wenn", "durch", "oder", "auch", "noch", "mehr",
        "aber", "nach", "über", "this", "that", "with", "from", "have", "been",
        "they", "their", "were", "will", "your", "what", "which",
    }
    freq: dict[str, int] = {}
    for w in words:
        if w not in stopwords:
            freq[w] = freq.get(w, 0) + 1
    total = len(words)
    density = {w: round(c / total * 100, 2) for w, c in freq.items()}
    return dict(sorted(density.items(), key=lambda x: -x[1])[:top_n])


def text_to_html_ratio(html: str, text: str) -> float:
    if not html:
        return 0.0
    return round(len(text) / len(html), 3)
