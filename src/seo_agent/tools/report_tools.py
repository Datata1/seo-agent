from __future__ import annotations
from pathlib import Path
from ..report.renderer import render_report
from ..models import ReportResult


async def generate_report(
    analysis_data: dict,
    output_format: str = "pdf",
    target_url: str = "",
    output_path: str = "reports",
) -> ReportResult:
    return await render_report(
        analysis_data=analysis_data,
        target_url=target_url,
        output_dir=output_path,
        output_format=output_format,
    )
