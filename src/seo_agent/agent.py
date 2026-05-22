from __future__ import annotations
import asyncio
from datetime import date
import anthropic
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from .config import ANTHROPIC_API_KEY, CLAUDE_MODEL, CLAUDE_MAX_TOKENS
from .tools.definitions import TOOL_DEFINITIONS
from .tools.registry import run_tool

console = Console()

SYSTEM_PROMPT = f"""Du bist ein professioneller SEO-Analyst und erstellst eine wissenschaftliche Hausarbeit für den Kurs "Suchmaschinenoptimierung" an einer deutschen Hochschule.

Deine Aufgabe: Analysiere die gegebene Website vollständig auf ihre SEO-Performance und leite priorisierte Optimierungspotenziale ab.

## Pflicht-Analyseschritte (in dieser Reihenfolge)

1. **Entdeckung**: fetch_robots_txt → fetch_sitemap → check_indexation → fetch_page
2. **Technische SEO**: run_pagespeed(mobile) → run_pagespeed(desktop) → check_http_status (mit URLs aus Sitemap)
3. **On-Page SEO**: analyze_onpage → bei JavaScript-lastigen Seiten zusätzlich get_rendered_html
4. **Content & GEO**: analyze_content → analyze_geo_readiness
5. **Interne Verlinkung**: crawl_internal_links (max_pages=30)
6. **Assets & Markup**: audit_images → extract_structured_data → analyze_international
7. **Off-Page**: analyze_offpage
8. **Dokumentation**: take_screenshot
9. **Bericht**: generate_report mit allen gesammelten Daten

## Wichtige Hinweise

- Rufe Tools systematisch und vollständig auf — überspringe keinen Schritt ohne Begründung
- Sammle alle Ergebnisse sorgfältig im analysis_data-Objekt für den Abschlussbericht
- Der finale Bericht soll auf Deutsch sein, akademisch formuliert und nach Relevanz priorisiert
- Bewerte jeden Befund nach Priorität: **Kritisch** (direkter Ranking-Impact), **Wichtig** (mittlerer Impact), **Optional** (Verbesserungspotenzial)
- Beziehe dich auf aktuelle SEO-Best-Practices (Core Web Vitals, E-E-A-T, GEO/AI-Readiness)
- Das heutige Datum ist: {date.today().isoformat()}

Beginne jetzt mit der Analyse. Rufe zuerst fetch_robots_txt auf."""


async def run_agent(url: str, output_dir: str = "reports") -> str:
    if not ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY ist nicht gesetzt. Bitte .env-Datei konfigurieren.")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    messages: list[dict] = [
        {
            "role": "user",
            "content": f"Analysiere bitte diese Website vollständig: {url}\n\nSpeichere den Bericht in: {output_dir}",
        }
    ]

    # Add cache_control to system prompt for cost savings on repeated runs
    system_with_cache = [
        {
            "type": "text",
            "text": SYSTEM_PROMPT,
            "cache_control": {"type": "ephemeral"},
        }
    ]

    tool_call_count = 0
    accumulated_data: dict = {"target_url": url, "output_dir": output_dir}

    console.print(f"\n[bold green]SEO-Agent gestartet[/bold green] → {url}\n")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Analysiere...", total=None)

        while True:
            try:
                response = client.messages.create(
                    model=CLAUDE_MODEL,
                    max_tokens=CLAUDE_MAX_TOKENS,
                    system=system_with_cache,
                    tools=TOOL_DEFINITIONS,
                    messages=messages,
                    betas=["prompt-caching-2024-07-31"],
                )
            except anthropic.BadRequestError as e:
                # Retry without cache beta if not supported
                response = client.messages.create(
                    model=CLAUDE_MODEL,
                    max_tokens=CLAUDE_MAX_TOKENS,
                    system=SYSTEM_PROMPT,
                    tools=TOOL_DEFINITIONS,
                    messages=messages,
                )

            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                # Extract final text response
                final_text = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        final_text += block.text
                progress.update(task, description="[green]Analyse abgeschlossen")
                console.print("\n[bold]Agenten-Zusammenfassung:[/bold]")
                console.print(final_text[:500] + "..." if len(final_text) > 500 else final_text)
                return final_text

            if response.stop_reason != "tool_use":
                break

            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue

                tool_call_count += 1
                progress.update(task, description=f"[cyan]Tool {tool_call_count}: {block.name}[/cyan]")
                console.log(f"  → {block.name}({_summarize_input(block.input)})")

                result_str = await run_tool(block.name, block.input)

                # Store key results for report generation
                _accumulate(accumulated_data, block.name, result_str)

                # Inject output_dir into generate_report calls
                if block.name == "generate_report":
                    import json
                    inp = block.input.copy()
                    inp.setdefault("output_path", output_dir)
                    if "analysis_data" not in inp or not inp["analysis_data"]:
                        inp["analysis_data"] = accumulated_data
                    result_str = await run_tool("generate_report", inp)

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result_str,
                })

            messages.append({"role": "user", "content": tool_results})

    return "Analyse beendet."


def _summarize_input(inp: dict) -> str:
    if "url" in inp:
        return inp["url"]
    if "base_url" in inp:
        return inp["base_url"]
    if "start_url" in inp:
        return inp["start_url"]
    if "urls" in inp:
        return f"{len(inp['urls'])} URLs"
    return str(list(inp.keys()))


def _accumulate(data: dict, tool_name: str, result_str: str) -> None:
    import json
    try:
        parsed = json.loads(result_str)
    except Exception:
        return
    key_map = {
        "fetch_robots_txt": "robots",
        "fetch_sitemap": "sitemap",
        "run_pagespeed": None,  # handled specially
        "check_indexation": "indexation",
        "analyze_onpage": "onpage",
        "analyze_content": "content",
        "analyze_geo_readiness": "geo",
        "crawl_internal_links": "internal_links",
        "audit_images": "images",
        "extract_structured_data": "structured_data",
        "analyze_international": "international",
        "analyze_offpage": "offpage",
        "take_screenshot": "screenshot",
    }
    key = key_map.get(tool_name)
    if key:
        data[key] = parsed
    elif tool_name == "run_pagespeed":
        strategy = parsed.get("strategy", "mobile")
        data[f"pagespeed_{strategy}"] = parsed
