# SEO-Analyse: https://www.hsc-wels.at

**Datum der Analyse:** 2026-05-22
**Erstellt mit:** KI-gestütztem SEO-Analyseagenten (Claude Sonnet)
**Kurs:** Suchmaschinenoptimierung

---

## Zusammenfassung der Hauptbefunde

Die folgende Analyse untersucht **https://www.hsc-wels.at** anhand von 9 SEO-Dimensionen und leitet priorisierte Handlungsempfehlungen ab.

### Kritische Befunde

- [!] **Keine robots.txt** erreichbar — Crawler erhalten keine Direktiven
- [!] **Keine XML-Sitemap** gefunden — URL-Inventar für Suchmaschinen fehlt
- [!] **Keine strukturierten Daten** (Schema.org / OpenGraph)

### Positiv

- [OK] Seite ist indexierbar
- [OK] Canonical-Tag korrekt gesetzt
- [OK] Keine kaputten internen Links
- [OK] HTTP leitet korrekt auf HTTPS um
- [OK] Viewport-Meta korrekt konfiguriert

---

## 1. Technische SEO

### 1.1 Crawlability & Indexierung

**robots.txt**

- **Status:** Nicht erreichbar [FEHLT]
- **URL:** `https://www.hsc-wels.at/robots.txt`
- Gesperrte Pfade (für alle Crawler): 0
- Sitemap-Verweise in robots.txt: 0

**XML-Sitemap**

- **Sitemap-URL:** `https://www.hsc-wels.at/sitemap.xml`
- **Gefundene URLs:** 0
- **Bild-Sitemap:** Nein
- **News-Sitemap:** Nein

**Indexierung**

- **noindex-Directive:** Nicht gesetzt [OK] (Seite ist indexierbar)
- **Meta-Robots:** `index, follow`
- **X-Robots-Tag:** `nicht gesetzt`
- **Canonical-Tag:** `https://www.hsc-wels.at`

### 1.2 Core Web Vitals & Ladegeschwindigkeit

| Metrik | Mobile | Desktop | Bewertung |
|--------|--------|---------|-----------|
| Performance-Score | 56/100 | 54/100 | [!] Verbesserungswürdig |
| LCP (Largest Contentful Paint) | 18644.1 ms | 2748.2 ms | [FEHLT] |
| CLS (Cumulative Layout Shift) | 0 | 1.0548 | [FEHLT] |
| FCP (First Contentful Paint) | 8465.1 ms | 1543.6 ms | |
| TTFB (Time to First Byte) | 1 ms | 2 ms | [OK] |

**Grenzwerte (Google Core Web Vitals):** LCP <= 2,5s | CLS <= 0,1 | FCP <= 1,8s | TTFB <= 800ms

### 1.3 Redirect-Ketten & Kanonisierung

- **Start-URL (Test):** `http://hsc-wels.at/`
- **Finale URL:** `https://hsc-wels.at/`
- **Anzahl Weiterleitungen:** 1 [OK] Optimal
- **HTTP -> HTTPS:** [OK] Ja
- **www -> non-www:** Keine www-Weiterleitung
- **Redirect-Loop:** [OK] Kein Loop

**Redirect-Kette:**

| Schritt | URL | Status |
|---------|-----|--------|
| 1 | `http://hsc-wels.at/` | 301 |
| 2 | `https://hsc-wels.at/` | 200 |

**Probleme:**
- [!] Canonical zeigt auf https://www.hsc-wels.at (mit www), Redirect landet aber auf https://hsc-wels.at (ohne www) — Canonical-Mismatch

### 1.4 Sicherheit & HTTPS

**Security-Score: 40/100**

| Sicherheitsmerkmal | Status |
|-------------------|--------|
| HTTPS aktiv | [OK] |
| HTTP -> HTTPS Redirect | [OK] |
| HSTS (Strict-Transport-Security) | [FEHLT] Fehlt |
| Content-Security-Policy | [FEHLT] Fehlt |
| X-Frame-Options | [FEHLT] Nicht gesetzt |
| X-Content-Type-Options: nosniff | [FEHLT] Fehlt |
| Referrer-Policy | [FEHLT] Nicht gesetzt |

**Sicherheitsprobleme:**
- [!] Strict-Transport-Security (HSTS) fehlt — Browser cachen HTTPS nicht
- [!] Content-Security-Policy fehlt — erhöhtes XSS-Risiko
- [!] X-Content-Type-Options: nosniff fehlt
- [!] Referrer-Policy fehlt — Referrer-Daten werden uneingeschränkt weitergegeben

### 1.5 Mobile-Optimierung

*Google verwendet seit 2019 Mobile-First Indexing: die mobile Version einer Seite ist die primäre Grundlage für das Ranking.*

**Mobile-Score: 80/100**

| Kriterium | Status |
|-----------|--------|
| Viewport-Meta-Tag | [OK] Korrekt (width=device-width, initial-scale=1) |
| Responsive CSS (Media Queries) | [FEHLT] Nicht gefunden |
| Schriftgrößen < 12 px | [OK] Keine |
| Tap-Targets < 40 px | [OK] Keine |

**Mobiler Screenshot (375 px):** `reports/screenshot_mobile_www_hsc-wels_at.png`
**Mobile-Probleme:**
- [!] Keine CSS Media Queries (@media max-width) in <style>-Blöcken gefunden — externes CSS prüfen, ob responsives Layout vorhanden

---

## 2. On-Page SEO & Snippet-Optimierung

### 2.1 Title-Tag

- **Text:** `HSC Wels - Sportunion Wels Handball`
- **Länge:** 35 Zeichen ([!] Zu kurz: <50 Zeichen)

### 2.2 Meta-Description

- **Text:** `Der HSC Wels - Sportunion Wels Handball Verein ist ein Verein, der sein Augenmerk auf die Jugendarbeit auslegt, aber die...`
- **Länge:** 381 Zeichen ([!] Zu lang: wird abgeschnitten)

### 2.3 Überschriftenstruktur

- **H1-Tags:** 2 — `Handball News aus Wels`  [!] Mehrere H1-Tags – nur eine H1 empfohlen!
- **H2-Tags:** 12
- **H3-Tags:** 11
H2-Überschriften:
  - `Genuss trifft Sport: Legato Wels wird neuer Partner der Welser Handballer`
  - `Alimentastic GmbH wird neuer Premium-Partner des HSC Wels`
  - `Willkommen beim HSC Wels: Novapart wird neuer Premium- und Hotelpartner`
  - `Start des HSC-Crowdfunding-Projekts`
  - `Neuen Partner gewonnen - Sparkasse Oberösterreich`
  - `Herzlich willkommen im Team, Sybille Prähofer!`

### 2.4 URL-Struktur

- **URL-Tiefe:** 0 Ebenen ([OK] Flach)
- **URL-Parameter:** Keine Parameter [OK]
- **Sprachattribut:** `de`
- **Wortanzahl auf der Seite:** 1935 Wörter

---

## 3. Content SEO & Content-Audit

### 3.1 E-E-A-T-Signale

*(Experience, Expertise, Authoritativeness, Trustworthiness)*

| E-E-A-T-Faktor | Status |
|----------------|--------|
| Autorenname erkennbar | [OK] |
| Autorenbiografie | [FEHLT] Fehlt |
| Veröffentlichungsdatum | [FEHLT] Fehlt |
| Aktualisierungsdatum | [FEHLT] Fehlt |
| Externe Quellen verlinkt | [OK] (14 ext. Links) |
| Quellen zitiert | [OK] |
| Impressum/Über-Uns-Link | [OK] |
| Kontaktlink | [OK] |

### 3.2 Inhaltsstruktur & Lesbarkeit

- **Wortanzahl:** 1935 Wörter
- **Absatzanzahl:** 54
- **Geschätzte Lesezeit:** 9.7 Minuten
- **Text-/HTML-Verhältnis:** 0.336 ([OK] Gut)
- **Strukturierte Überschriften:** [OK]

### 3.3 Keyword-Dichte (Top-10)

| Keyword | Dichte |
|---------|--------|
| wels | 4.62% |
| partner | 1.24% |
| sich | 1.24% |
| handball | 0.99% |
| neuen | 0.74% |
| unter | 0.74% |
| anzeigen | 0.66% |
| schliessen | 0.66% |
| zusammenarbeit | 0.66% |
| vereins | 0.58% |
| hsc wels | 1.71% |
| handball österreich | 0.05% |

---

## 4. Interne Verlinkung

### 4.1 Link-Graph-Übersicht

- **Gecrawlte Seiten:** 47
- **Gesamte interne Links:** 995
- **Eindeutige Ziel-URLs:** 46
- **Maximale Klicktiefe:** 3 Klicks
- **Durchschnittliche Klicktiefe:** 1.87 Klicks

### 4.2 Kaputte Links (Broken Links)

[OK] Keine kaputten internen Links gefunden.

### 4.3 Seitenstruktur nach Klicktiefe

- **Tiefe 0:** 1 Seiten
- **Tiefe 1:** 13 Seiten
- **Tiefe 2:** 23 Seiten
- **Tiefe 3:** 9 Seiten

---

## 5. Off-Page SEO

### 5.1 Brand-Suchvolumen-Trend

- **Analysierte Brand:** `HSC Wels`
- Keine Google Trends-Daten verfügbar

> **Hinweis:** Vollständige Backlink-Analyse erfordert kostenpflichtige Tools (Ahrefs, SEMrush, Moz).

---

## 6. Bild-SEO

### 6.1 Übersicht

| Metrik | Wert | Bewertung |
|--------|------|-----------|
| Gesamte Bilder | 21 | |
| Ohne Alt-Text | 4 | [!] Alt-Texte fehlen |
| Leerer Alt-Text | 5 | |
| WebP-Format | 0 (0%) | [!] Modernere Formate empfohlen |

### 6.2 Bilder ohne Alt-Text

[OK] Alle Bilder haben Alt-Attribute.

---

## 7. Internationale SEO

### 7.1 Domain-Strategie

- **Domain-Typ:** ccTLD
- **TLD:** `.at`
- **Erkannte Sprache:** `de`
- **Sprache im URL-Pfad:** Nein

### 7.2 hreflang-Implementierung

[!] **Keine hreflang-Tags** gefunden. Bei mehrsprachigen Inhalten oder DACH-Targeting (DE/AT/CH) sind hreflang-Tags empfohlen, um Duplicate-Content-Probleme zu vermeiden.

---

## 8. Strukturierte Daten

### 8.1 Schema.org-Implementierung

- **Strukturierte Daten vorhanden:** [FEHLT] Keine strukturierten Daten gefunden
- **Gefundene Schema-Typen:** Keine
- **Rich-Snippet-berechtigt:** Keine

> **Empfehlung:** Strukturierte Daten (JSON-LD) implementieren, um Rich Snippets in den Suchergebnissen zu aktivieren. Für eine Website dieser Art empfehlen sich: `Organization`, `WebSite`, `BreadcrumbList`.

---

## 9. GEO (Generative Engine Optimization)

*GEO bezeichnet die Optimierung von Inhalten für KI-gestützte Suchmaschinen (Google AI Overviews, ChatGPT, Perplexity etc.).*

### 9.1 KI-Lesbarkeits-Score

**Score: 35/100** [FEHLT] Kritisch – KI-Optimierung fehlt

| GEO-Kriterium | Status |
|---------------|--------|
| Zusammenfassung am Seitenanfang | [FEHLT] Fehlt |
| Nummerierte Listen / Schritt-für-Schritt | [FEHLT] Fehlt |
| FAQ-Bereich | [FEHLT] Fehlt |
| Tabellen | [FEHLT] Fehlt |
| Definitionsabschnitte | [FEHLT] Fehlt |
| Zitierbare Aussagen (>5) | [OK] (13) |
| Ø Absatzlänge | 29 Wörter  |

### 9.2 GEO-Empfehlungen

- Kurze Zusammenfassung oder TL;DR-Abschnitt am Seitenanfang hinzufügen.
- FAQ-Bereich mit häufigen Nutzerfragen ergänzen (fördert Featured Snippets und AI-Zitate).
- Nummerierte Listen für Schritt-für-Schritt-Anleitungen verwenden.
- Vergleichstabellen oder Übersichtstabellen einsetzen.

---

## 10. Priorisierte Handlungsempfehlungen

Die folgende Tabelle fasst alle identifizierten Optimierungspotenziale nach Priorität zusammen:

| Priorität | Maßnahme | Bereich | Erwarteter Impact |
|-----------|----------|---------|-------------------|
| **Wichtig** | Title-Tag auf 50-60 Zeichen optimieren (aktuell: 35 Zeichen) | On-Page | Mittel — CTR und Snippet-Kontrolle |
| **Wichtig** | H1-Tag korrigieren (2 H1-Tags gefunden, genau 1 empfohlen) | On-Page | Mittel — Struktur und Ranking-Signal |
| **Wichtig** | JSON-LD Strukturierte Daten implementieren | Strukturierte Daten | Mittel — Rich Snippets und AI-Sichtbarkeit |
| **Wichtig** | 4 Bilder mit fehlenden Alt-Texten optimieren | Bild-SEO | Mittel — Barrierefreiheit und Bild-SEO |
| **Optional** | Bilder in WebP-Format konvertieren (aktuell: 0% WebP) | Bild-SEO / Ladezeit | Niedrig-Mittel — Ladezeit-Optimierung |
| **Optional** | GEO-Score verbessern: FAQ-Bereich, Zusammenfassungen und strukturierte Abschnitte hinzufügen | GEO | Mittel — Sichtbarkeit in AI-Antworten |
| **Optional** | hreflang-Tags prüfen (bei DACH-Targeting: DE/AT/CH) | Internationale SEO | Niedrig — bei rein deutschem Publikum nicht zwingend |

---

## Anhang

### A. Technische Rohdaten

**Screenshot der Startseite:** `reports/screenshot_www_hsc-wels_at.png`

**PageSpeed Mobile (Zusammenfassung):**
```json
{
  "url": "https://www.hsc-wels.at",
  "strategy": "mobile",
  "performance_score": 56,
  "fcp_ms": 8465.1,
  "lcp_ms": 18644.1,
  "cls": 0,
  "fid_ms": 0,
  "ttfb_ms": 1,
  "opportunities": [],
  "diagnostics": [],
  "data_source": "lighthouse"
}
```

**Sitemap-Informationen:**
```json
{
  "sitemap_url": "https://www.hsc-wels.at/sitemap.xml",
  "urls": [],
  "total_count": 0,
  "has_images": false,
  "has_news": false,
  "has_video": false,
  "last_modified": null
}
```

### B. Quellen & Methodik

- Google PageSpeed Insights API v5 (Felddaten + Labordaten)
- Google Lighthouse (integriert in PageSpeed Insights)
- Technische Analyse via httpx/BeautifulSoup/Playwright
- Schema-Extraktion via extruct (JSON-LD, Microdata, RDFa, OpenGraph)
- Brand-Trend-Daten: Google Trends (pytrends)
- Off-Page-Analyse: Kostenlose Daten; vollständige Backlink-Analyse erfordert kostenpflichtige Tools (Ahrefs, SEMrush, Sistrix, XOVI)

---

*Erstellt am 2026-05-22 | SEO-Analyse-Agent v1.0 | Kurs: Suchmaschinenoptimierung*