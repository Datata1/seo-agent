"""
JSON schema definitions for all tools exposed to Claude.
Each entry maps 1:1 to an async callable in registry.py.
"""

TOOL_DEFINITIONS = [
    {
        "name": "fetch_page",
        "description": "Lädt eine Webseite herunter und gibt HTML, Status-Code, Header und Redirect-Kette zurück. Setze rendered=true für JavaScript-gerenderte Seiten (nutzt Playwright).",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Vollständige URL der Seite"},
                "rendered": {"type": "boolean", "description": "true = Playwright (JavaScript-Rendering), false = httpx (Standard)", "default": False},
            },
            "required": ["url"],
        },
    },
    {
        "name": "check_http_status",
        "description": "Prüft HTTP-Statuscodes für eine Liste von URLs (HEAD-Requests). Erkennt 404, 5xx, Weiterleitungen.",
        "input_schema": {
            "type": "object",
            "properties": {
                "urls": {"type": "array", "items": {"type": "string"}, "description": "Liste der zu prüfenden URLs"},
            },
            "required": ["urls"],
        },
    },
    {
        "name": "fetch_robots_txt",
        "description": "Lädt und analysiert die robots.txt der Website. Gibt gesperrte Pfade, Sitemap-URLs und Crawl-Delay zurück.",
        "input_schema": {
            "type": "object",
            "properties": {
                "base_url": {"type": "string", "description": "Basis-URL der Website (z.B. https://example.de)"},
            },
            "required": ["base_url"],
        },
    },
    {
        "name": "fetch_sitemap",
        "description": "Parst die XML-Sitemap(s) der Website. Unterstützt Sitemap-Index, gzip und rekursive Sitemaps.",
        "input_schema": {
            "type": "object",
            "properties": {
                "base_url": {"type": "string", "description": "Basis-URL der Website"},
                "max_urls": {"type": "integer", "description": "Maximale Anzahl URLs (Standard: 200)", "default": 200},
            },
            "required": ["base_url"],
        },
    },
    {
        "name": "run_pagespeed",
        "description": "Führt Google PageSpeed Insights v5 aus. Gibt Performance-Score, Core Web Vitals (LCP, CLS, FCP, TTFB) und Optimierungspotenziale zurück.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der zu prüfenden Seite"},
                "strategy": {"type": "string", "enum": ["mobile", "desktop"], "description": "Gerätetyp (Standard: mobile)", "default": "mobile"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "check_indexation",
        "description": "Prüft ob eine Seite von Google indexiert werden kann. Analysiert meta robots, X-Robots-Tag und Canonical-Tag.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der zu prüfenden Seite"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "analyze_onpage",
        "description": "Analysiert On-Page SEO-Elemente: Title-Tag (Länge, Keyword), Meta-Description, H1-H3-Struktur, URL-Tiefe, Wortanzahl, Canonical.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der zu analysierenden Seite"},
                "rendered": {"type": "boolean", "description": "Playwright-Rendering verwenden", "default": False},
            },
            "required": ["url"],
        },
    },
    {
        "name": "analyze_content",
        "description": "Analysiert Content-SEO: E-E-A-T-Signale, Wortanzahl, Keyword-Dichte, Duplicate-Content-Fingerprint, GEO-Bereitschaft.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der zu analysierenden Seite"},
                "target_keywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Ziel-Keywords für Dichte-Berechnung (optional)",
                    "default": [],
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "analyze_geo_readiness",
        "description": "Bewertet die GEO-Bereitschaft (Generative Engine Optimization) für KI-Suchmaschinen: Zusammenfassungen, Listen, FAQ, zitierbare Aussagen, E-E-A-T.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der zu analysierenden Seite"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "crawl_internal_links",
        "description": "Crawlt interne Links der Website via BFS. Findet kaputte Links (404/non-200), analysiert Anchor-Texte und Klicktiefe.",
        "input_schema": {
            "type": "object",
            "properties": {
                "start_url": {"type": "string", "description": "Start-URL für den Crawl"},
                "max_pages": {"type": "integer", "description": "Maximale Anzahl zu crawlender Seiten (Standard: 50)", "default": 50},
            },
            "required": ["start_url"],
        },
    },
    {
        "name": "audit_images",
        "description": "Prüft Bilder auf Alt-Attribute, WebP-Format, Dateinamen und Lazy-Loading. check_dimensions=true lädt Bilder herunter für genaue Größenangaben (langsamer).",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der Seite"},
                "check_dimensions": {"type": "boolean", "description": "Bildgrößen per Download prüfen", "default": False},
            },
            "required": ["url"],
        },
    },
    {
        "name": "extract_structured_data",
        "description": "Extrahiert strukturierte Daten: JSON-LD, Microdata, RDFa, OpenGraph, Twitter Cards. Gibt Schema.org-Typen und Rich-Snippet-Berechtigung zurück.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der zu analysierenden Seite"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "analyze_international",
        "description": "Analysiert Internationale SEO: hreflang-Tags, Domain-Strategie (ccTLD/gTLD/Unterverzeichnis), erkannte Sprache.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der zu analysierenden Seite"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "analyze_offpage",
        "description": "Analysiert Off-Page-Signale über Google Trends (kostenlos). Gibt Brand-Suchvolumen-Trend zurück. Hinweis: Vollständige Backlink-Analyse erfordert kostenpflichtige Tools.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der Website"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "take_screenshot",
        "description": "Erstellt einen Screenshot der Seite mit Playwright. Für visuelle Dokumentation im Bericht.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der Seite"},
                "output_dir": {"type": "string", "description": "Ausgabeverzeichnis für den Screenshot", "default": "reports"},
                "viewport_width": {"type": "integer", "description": "Viewport-Breite in Pixeln", "default": 1280},
                "viewport_height": {"type": "integer", "description": "Viewport-Höhe in Pixeln", "default": 900},
            },
            "required": ["url"],
        },
    },
    {
        "name": "get_rendered_html",
        "description": "Lädt eine Seite mit Playwright (nach JavaScript-Ausführung). Gibt gerenderten HTML, JS-Fehler, Console-Logs und Ladezeit zurück.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL der Seite"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "generate_report",
        "description": "Generiert den finalen SEO-Bericht als Markdown und PDF aus den gesammelten Analysedaten. Muss am Ende aufgerufen werden.",
        "input_schema": {
            "type": "object",
            "properties": {
                "analysis_data": {
                    "type": "object",
                    "description": "Gesammelte Analysedaten aus allen vorherigen Tool-Aufrufen",
                },
                "target_url": {"type": "string", "description": "Analysierte Website-URL"},
                "output_path": {"type": "string", "description": "Ausgabeverzeichnis (Standard: reports)", "default": "reports"},
            },
            "required": ["analysis_data", "target_url"],
        },
    },
]
