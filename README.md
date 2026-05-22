# SEO-Analyse-Agent

Ein SEO-Analyseagent als **MCP-Server** für Claude Code. Du brauchst keinen eigenen API-Key — Claude Code nutzt deinen bestehenden Account. Der Agent stellt 17 SEO-Tools bereit, die du per Chat-Nachricht aufrufst. Das Ergebnis ist ein strukturierter deutscher Bericht als Markdown, HTML und PDF.

---

## Voraussetzungen

- [Claude Code](https://claude.ai/code) (bereits installiert — du liest diese Datei darin)
- Python 3.13+ und [uv](https://docs.astral.sh/uv/)
- Optional: kostenloser [Google PageSpeed API Key](https://console.cloud.google.com/) *(empfohlen, sonst ist das Tageslimit schnell erschöpft)*

---

## Einmalige Einrichtung

```bash
# 1. Abhängigkeiten installieren
uv sync

# 2. Playwright-Browser installieren
uv run playwright install chromium
```

Das war's. Der MCP-Server ist über `.mcp.json` bereits für dieses Projekt registriert. Claude Code lädt ihn automatisch beim nächsten Start.

### PageSpeed API Key (optional, aber empfohlen)

Ohne Key teilst du dir das kostenlose Tageslimit mit allen anderen — es ist schnell ausgeschöpft.

1. [console.cloud.google.com](https://console.cloud.google.com) → **APIs & Services → Bibliothek** → „PageSpeed Insights API" aktivieren
2. **APIs & Services → Anmeldedaten** → API-Schlüssel erstellen
3. In `.env` eintragen:
   ```
   PAGESPEED_API_KEY=AIza...
   ```

---

## Verwendung

**Starte Claude Code neu** (damit der MCP-Server geladen wird), dann schreib einfach:

> Analysiere https://example.de vollständig und erstelle einen deutschen SEO-Bericht als PDF in ./reports/

Claude Code ruft die Tools selbstständig auf und legt am Ende folgende Dateien an:

```
reports/
├── seo-analyse-example-de-2026-05-22.md
├── seo-analyse-example-de-2026-05-22.html
├── seo-analyse-example-de-2026-05-22.pdf
└── screenshot_example_de.png
```

---

## Was wird analysiert?

| # | Bereich | Was wird geprüft |
|---|---------|------------------|
| 1 | **Technische SEO** | robots.txt, XML-Sitemap, HTTP-Status, Weiterleitungen, Core Web Vitals (LCP, CLS, FCP, TTFB), Indexierbarkeit |
| 2 | **On-Page SEO & Snippets** | Title-Tag (Länge, Keyword), Meta-Description, H1–H3-Struktur, URL-Tiefe, Canonical-Tag |
| 3 | **Content SEO** | E-E-A-T-Signale (Autor, Datum, Quellen), Wortanzahl, Keyword-Dichte, Duplicate-Content-Fingerprint |
| 4 | **Interne Verlinkung** | Link-Graph (BFS-Crawl), kaputte Links (404/non-200), Anchor-Texte, Klicktiefe |
| 5 | **Off-Page SEO** | Brand-Suchvolumen-Trend via Google Trends *(Vollanalyse erfordert kostenpflichtige Tools)* |
| 6 | **Bild-SEO** | Alt-Attribute, WebP-Anteil, Dateinamen, Lazy-Loading |
| 7 | **Internationale SEO** | hreflang-Tags, Domain-Strategie (ccTLD/gTLD/Unterverzeichnis), Spracherkennung |
| 8 | **Strukturierte Daten** | JSON-LD, Microdata, RDFa, OpenGraph, Rich-Snippet-Berechtigung |
| 9 | **GEO (Generative Engine Optimization)** | KI-Lesbarkeit, zitierbare Aussagen, FAQ-Bereiche, E-E-A-T für KI-Antworten |

Am Ende erstellt Claude eine **priorisierte Handlungsempfehlungstabelle** (Kritisch / Wichtig / Optional).

---

## Architektur

```
.mcp.json                   ← MCP-Server-Registrierung für Claude Code
src/seo_agent/
├── mcp_server.py           ← FastMCP-Server — 17 Tools für Claude Code
├── config.py               ← Umgebungsvariablen & Konstanten
├── models.py               ← Pydantic-Modelle für alle Tool-Rückgaben
├── tools/                  ← Implementierung der 17 Analyse-Tools
│   ├── http_tools.py           fetch_page, check_http_status
│   ├── technical.py            fetch_robots_txt, fetch_sitemap, run_pagespeed, check_indexation
│   ├── onpage.py               analyze_onpage
│   ├── content.py              analyze_content
│   ├── geo.py                  analyze_geo_readiness
│   ├── internal_links.py       crawl_internal_links
│   ├── images.py               audit_images
│   ├── structured_data.py      extract_structured_data
│   ├── international.py        analyze_international
│   ├── offpage.py              analyze_offpage
│   └── browser_tools.py        take_screenshot, get_rendered_html (Playwright)
├── crawlers/               ← HTTP-Crawler (robots.txt, Sitemap, BFS-Link-Crawler)
├── analyzers/              ← PageSpeed API, Content-Analyse, Bildanalyse
└── report/                 ← Jinja2-Templates → Markdown / HTML / PDF (WeasyPrint)
```

**Warum MCP statt eigenem API-Key?**
Claude Code ist bereits mit deinem Account verbunden. Der MCP-Server stellt nur die Daten-Tools bereit — das Reasoning übernimmt Claude Code. Kein separater Key, kein extra Kosten-Tracking.

---

## Konfiguration (.env, optional)

```env
# Empfohlen: kostenloser Key von console.cloud.google.com
PAGESPEED_API_KEY=AIza...

# Playwright
PLAYWRIGHT_HEADLESS=true
PLAYWRIGHT_TIMEOUT_MS=30000

# Crawler-Limits
MAX_CRAWL_PAGES=50
MAX_IMAGES_TO_CHECK=100
```
