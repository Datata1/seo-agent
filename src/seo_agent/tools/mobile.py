from __future__ import annotations
import os
import re
from bs4 import BeautifulSoup
from ..models import MobileResult
from .http_tools import fetch_page

_FONT_SIZE_RE = re.compile(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", re.IGNORECASE)
_TAP_W_RE = re.compile(r"width\s*:\s*(\d+)px", re.IGNORECASE)
_TAP_H_RE = re.compile(r"height\s*:\s*(\d+)px", re.IGNORECASE)


async def analyze_mobile(url: str, output_dir: str = "reports") -> MobileResult:
    page = await fetch_page(url)
    soup = BeautifulSoup(page.html, "lxml")
    issues: list[str] = []

    # --- Viewport meta ---
    vp_tag = soup.find("meta", attrs={"name": lambda n: n and n.lower() == "viewport"})
    viewport_content = vp_tag.get("content", "").strip() if vp_tag else None
    has_viewport_meta = viewport_content is not None
    viewport_is_correct = bool(
        viewport_content and "width=device-width" in viewport_content.lower()
    )

    # --- CSS media queries in <style> blocks ---
    style_css = "\n".join(s.get_text() for s in soup.find_all("style"))
    has_mobile_stylesheet = bool(
        re.search(r"@media\s*[^{]*max-width", style_css, re.IGNORECASE | re.DOTALL)
    )

    # --- Tiny tap targets (inline style heuristic) ---
    tap_target_issues = 0
    for el in soup.find_all(["a", "button"]):
        style = el.get("style", "")
        ws = _TAP_W_RE.findall(style)
        hs = _TAP_H_RE.findall(style)
        if (ws and int(ws[0]) < 40) or (hs and int(hs[0]) < 40):
            tap_target_issues += 1

    # --- Tiny font sizes in inline styles ---
    font_size_issues = sum(
        1
        for el in soup.find_all(style=True)
        for size in _FONT_SIZE_RE.findall(el.get("style", ""))
        if float(size) < 12
    )

    # --- Score ---
    score = 0
    if viewport_is_correct:
        score += 40
    elif has_viewport_meta:
        score += 20
        issues.append("Viewport-Meta vorhanden, aber 'width=device-width' fehlt")
    else:
        issues.append(
            "Kein Viewport-Meta-Tag — Seite nicht für Mobilgeräte konfiguriert "
            "(Google Mobile-First Indexing seit 2019!)"
        )

    if has_mobile_stylesheet:
        score += 20
    else:
        issues.append(
            "Keine CSS Media Queries (@media max-width) in <style>-Blöcken gefunden — "
            "externes CSS prüfen, ob responsives Layout vorhanden"
        )

    if font_size_issues == 0:
        score += 20
    else:
        issues.append(
            f"{font_size_issues} Element(e) mit Schriftgröße < 12 px (zu klein für Mobilgeräte)"
        )

    if tap_target_issues == 0:
        score += 20
    else:
        issues.append(
            f"{tap_target_issues} Link/Button mit explizit gesetzter Größe < 40 px "
            "(Google empfiehlt Tap-Targets ≥ 48 × 48 px)"
        )

    # --- Playwright mobile screenshot ---
    mobile_screenshot_path: str | None = None
    try:
        from playwright.async_api import async_playwright
        from urllib.parse import urlparse

        safe = urlparse(url).netloc.replace(".", "_").replace(":", "_")
        screenshot_path = os.path.join(output_dir, f"screenshot_mobile_{safe}.png")
        os.makedirs(output_dir, exist_ok=True)

        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=True)
            context = await browser.new_context(viewport={"width": 375, "height": 812})
            pw_page = await context.new_page()
            await pw_page.goto(url, wait_until="networkidle", timeout=30_000)
            await pw_page.screenshot(path=screenshot_path, full_page=False)
            await browser.close()

        mobile_screenshot_path = screenshot_path
    except Exception:
        pass

    return MobileResult(
        url=url,
        has_viewport_meta=has_viewport_meta,
        viewport_content=viewport_content,
        viewport_is_correct=viewport_is_correct,
        has_mobile_stylesheet=has_mobile_stylesheet,
        tap_target_issues=tap_target_issues,
        font_size_issues=font_size_issues,
        mobile_screenshot_path=mobile_screenshot_path,
        mobile_score=score,
        issues=issues,
    )
