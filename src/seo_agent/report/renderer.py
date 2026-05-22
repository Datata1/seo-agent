from __future__ import annotations
import io
import json
import re
import base64
from datetime import date
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
import markdown as md
from ..models import ReportResult

_TEMPLATE_DIR = Path(__file__).parent / "templates"


def _compute_seo_scores(data: dict) -> dict[str, int]:
    """Score each SEO dimension 0–100 for the radar chart and score cards."""
    scores: dict[str, int] = {}

    robots = data.get("robots", {})
    sitemap = data.get("sitemap", {})
    indexation = data.get("indexation", {})
    t = 0
    if robots.get("is_accessible"):
        t += 34
    if sitemap.get("total_count", 0) > 0:
        t += 33
    if not indexation.get("is_noindex"):
        t += 33
    scores["Technisch"] = t

    psi = data.get("pagespeed_mobile", {})
    ps = psi.get("performance_score", -1)
    scores["Performance"] = max(0, ps) if ps >= 0 else 0

    sec = data.get("security", {})
    scores["Sicherheit"] = sec.get("security_score", 0) if sec else 0

    mob = data.get("mobile", {})
    scores["Mobile"] = mob.get("mobile_score", 0) if mob else 0

    onpage = data.get("onpage", {})
    op = 0
    if onpage.get("title"):
        op += 25 if onpage["title"].get("is_optimal_length") else 12
    meta = onpage.get("meta_description", {})
    if meta and meta.get("is_optimal_length"):
        op += 25
    elif meta and meta.get("text"):
        op += 12
    h1 = onpage.get("h1_tags", [])
    if len(h1) == 1:
        op += 25
    elif len(h1) > 1:
        op += 10
    if onpage.get("canonical_is_self"):
        op += 25
    elif onpage.get("has_canonical"):
        op += 10
    scores["On-Page"] = min(100, op)

    content = data.get("content", {})
    eeat = content.get("eeat", {})
    c = int(
        eeat.get("has_author_name", False) * 15
        + eeat.get("has_publication_date", False) * 15
        + eeat.get("has_impressum", False) * 20
        + eeat.get("has_contact_link", False) * 15
        + eeat.get("sources_cited", False) * 10
        + min(content.get("word_count", 0), 1000) / 1000 * 25
    )
    scores["Content"] = min(100, c)

    links = data.get("internal_links", {})
    broken = len(links.get("broken_links", []))
    scores["Verlinkung"] = max(0, 100 - broken * 20)

    sd = data.get("structured_data", {})
    sd_score = 0
    if sd.get("has_any_schema"):
        sd_score += 60
    if sd.get("opengraph"):
        sd_score += 20
    if sd.get("twitter_card"):
        sd_score += 20
    scores["Struct. Daten"] = sd_score

    geo = data.get("geo", {})
    scores["GEO"] = geo.get("ai_readability_score", 0) if geo else 0

    return scores


def _generate_charts(data: dict, scores: dict[str, int]) -> dict[str, str]:
    """Return base64 PNG data URIs for embedded charts."""
    charts: dict[str, str] = {}

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np

        # ── Radar chart ────────────────────────────────────────────────────
        labels = list(scores.keys())
        vals = np.array(list(scores.values()), dtype=float)
        N = len(labels)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False)
        angles_plot = np.append(angles, angles[0])
        vals_plot = np.append(vals, vals[0])

        fig, ax = plt.subplots(figsize=(5.2, 5.2), subplot_kw=dict(polar=True), facecolor="white")
        fig.patch.set_facecolor("white")
        ax.set_facecolor("#f9fafb")
        ax.fill(angles_plot, vals_plot, alpha=0.18, color="#2563eb")
        ax.plot(angles_plot, vals_plot, linewidth=1.8, color="#2563eb", linestyle="-")
        for ang, val in zip(angles, vals):
            color = "#16a34a" if val >= 70 else ("#d97706" if val >= 40 else "#dc2626")
            ax.plot(ang, val, "o", color=color, markersize=8, zorder=5)
        ax.set_xticks(angles)
        ax.set_xticklabels(labels, fontsize=9.5, color="#374151")
        ax.set_ylim(0, 100)
        ax.set_yticks([25, 50, 75, 100])
        ax.set_yticklabels(["25", "50", "75", "100"], fontsize=7.5, color="#9ca3af")
        ax.grid(True, color="#d1d5db", linewidth=0.7, alpha=0.7)
        ax.spines["polar"].set_color("#d1d5db")
        ax.set_title("SEO-Dimensionen", fontsize=11, fontweight="bold", color="#1f2937", pad=18)
        plt.tight_layout(pad=1.2)

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        buf.seek(0)
        charts["radar"] = "data:image/png;base64," + base64.b64encode(buf.read()).decode()

        # ── Core Web Vitals chart ──────────────────────────────────────────
        psi_m = data.get("pagespeed_mobile", {})
        psi_d = data.get("pagespeed_desktop", {})
        cwv_data = {
            "LCP (ms)\nZiel < 2.500": (2500, psi_m.get("lcp_ms"), psi_d.get("lcp_ms")),
            "FCP (ms)\nZiel < 1.800": (1800, psi_m.get("fcp_ms"), psi_d.get("fcp_ms")),
            "TTFB (ms)\nZiel < 800": (800, psi_m.get("ttfb_ms"), psi_d.get("ttfb_ms")),
        }
        has_cwv = any(m or d for _, m, d in cwv_data.values())

        if has_cwv:
            fig, axes = plt.subplots(1, 3, figsize=(9.5, 3.8), facecolor="white")
            fig.patch.set_facecolor("white")
            for ax, (label, (threshold, mv, dv)) in zip(axes, cwv_data.items()):
                names, vals_bar, colors = [], [], []
                for name, val in (("Mobile", mv), ("Desktop", dv)):
                    if val is not None:
                        names.append(name)
                        vals_bar.append(val)
                        colors.append("#ef4444" if val > threshold else "#22c55e")
                if not names:
                    ax.set_visible(False)
                    continue
                bars = ax.bar(names, vals_bar, color=colors, alpha=0.85, width=0.45, zorder=3)
                ax.axhline(threshold, color="#f59e0b", linewidth=1.8, linestyle="--",
                           label=f"Ziel: {threshold:,}", zorder=4)
                ax.set_title(label, fontsize=9, fontweight="bold", color="#1f2937", pad=6)
                ax.spines[["top", "right"]].set_visible(False)
                ax.tick_params(labelsize=8.5)
                ax.set_facecolor("#fafafa")
                ax.grid(axis="y", alpha=0.3, linewidth=0.6)
                ax.legend(fontsize=7.5, framealpha=0.8)
                for bar in bars:
                    h = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width() / 2, h + max(50, h * 0.02),
                            f"{int(h):,}", ha="center", va="bottom", fontsize=8.5, fontweight="600")
            fig.suptitle("Core Web Vitals — Mobile vs. Desktop", fontsize=10.5,
                         fontweight="bold", color="#1f2937", y=1.04)
            plt.tight_layout(pad=1.5)
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="white")
            plt.close(fig)
            buf.seek(0)
            charts["cwv"] = "data:image/png;base64," + base64.b64encode(buf.read()).decode()

    except Exception:
        pass  # matplotlib optional — report still works without charts

    return charts


def _apply_badges(html: str) -> str:
    """Replace [OK] / [FEHLT] / [!] with styled HTML badges."""
    html = re.sub(r"\[OK\]", '<span class="badge-ok">✓ OK</span>', html)
    html = re.sub(r"\[FEHLT\]", '<span class="badge-fail">✗ FEHLT</span>', html)
    html = re.sub(r"\[!\]", '<span class="badge-warn">⚠ Warnung</span>', html)
    return html


async def render_report(
    analysis_data: dict,
    target_url: str,
    output_dir: str = "reports",
    output_format: str = "pdf",
) -> ReportResult:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    from urllib.parse import urlparse
    safe = urlparse(target_url).netloc.replace(".", "-").replace(":", "-") or "report"
    today = date.today().isoformat()
    base_name = f"seo-analyse-{safe}-{today}"

    # trim_blocks + lstrip_blocks eliminates spurious blank lines from {% if %} tags
    env = Environment(
        loader=FileSystemLoader(str(_TEMPLATE_DIR)),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("hausarbeit.md.j2")

    rendered_md = template.render(
        data=analysis_data,
        target_url=target_url,
        date=today,
        json=json,
    )
    # Collapse 3+ consecutive blank lines left by empty {% if %} blocks
    rendered_md = re.sub(r"\n{3,}", "\n\n", rendered_md)

    md_path = out / f"{base_name}.md"
    md_path.write_text(rendered_md, encoding="utf-8")

    pdf_path: str | None = None
    if output_format in ("pdf", "html"):
        html_body = md.markdown(
            rendered_md,
            extensions=["tables", "fenced_code", "toc", "nl2br"],
        )

        scores = _compute_seo_scores(analysis_data)
        charts = _generate_charts(analysis_data, scores)

        html_template = env.get_template("hausarbeit.html.j2")
        full_html = html_template.render(
            body=_apply_badges(html_body),
            target_url=target_url,
            date=today,
            scores=scores,
            charts=charts,
            data=analysis_data,
        )

        html_path = out / f"{base_name}.html"
        html_path.write_text(full_html, encoding="utf-8")

        if output_format == "pdf":
            try:
                from weasyprint import HTML
                pdf_out = out / f"{base_name}.pdf"
                HTML(string=full_html, base_url=str(out)).write_pdf(str(pdf_out))
                pdf_path = str(pdf_out)
            except Exception:
                import subprocess
                import shutil
                pandoc_bin = shutil.which("pandoc")
                if pandoc_bin:
                    pdf_out = out / f"{base_name}.pdf"
                    proc = subprocess.run(
                        [
                            pandoc_bin, str(md_path),
                            "-o", str(pdf_out),
                            "--pdf-engine=xelatex",
                            "-V", "geometry:margin=2.5cm",
                            "-V", "lang=de",
                            "-V", "fontsize=11pt",
                        ],
                        capture_output=True,
                        text=True,
                        timeout=120,
                    )
                    if proc.returncode == 0 and pdf_out.exists():
                        pdf_path = str(pdf_out)

    word_count = len(rendered_md.split())
    sections = [line.lstrip("# ").strip() for line in rendered_md.splitlines() if line.startswith("## ")]

    return ReportResult(
        report_path=str(md_path),
        pdf_path=pdf_path,
        word_count=word_count,
        sections=sections,
    )
