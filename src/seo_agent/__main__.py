from __future__ import annotations
import argparse
import asyncio
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="seo-agent",
        description="KI-gestützter SEO-Analyseagent — erstellt eine vollständige SEO-Analyse als PDF-Bericht.",
    )
    parser.add_argument("url", help="URL der zu analysierenden Website (z.B. https://example.de)")
    parser.add_argument(
        "--output",
        default="reports",
        metavar="DIR",
        help="Ausgabeverzeichnis für den Bericht (Standard: ./reports/)",
    )

    args = parser.parse_args()

    url = args.url
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    output_dir = str(Path(args.output).resolve())

    from .agent import run_agent
    asyncio.run(run_agent(url=url, output_dir=output_dir))


if __name__ == "__main__":
    main()
