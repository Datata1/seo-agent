from __future__ import annotations
import json
from typing import Any, Callable, Coroutine
from pydantic import BaseModel

from .http_tools import fetch_page, check_http_status
from .technical import fetch_robots_txt, fetch_sitemap, run_pagespeed, check_indexation
from .onpage import analyze_onpage
from .content import analyze_content
from .geo import analyze_geo_readiness
from .internal_links import crawl_internal_links
from .images import audit_images
from .structured_data import extract_structured_data
from .international import analyze_international
from .offpage import analyze_offpage
from .browser_tools import take_screenshot, get_rendered_html
from .report_tools import generate_report


def _serializable(obj: Any) -> Any:
    if isinstance(obj, BaseModel):
        return obj.model_dump()
    if isinstance(obj, list):
        return [_serializable(i) for i in obj]
    if isinstance(obj, dict):
        return {k: _serializable(v) for k, v in obj.items()}
    return obj


TOOL_REGISTRY: dict[str, Callable[..., Coroutine]] = {
    "fetch_page": fetch_page,
    "check_http_status": check_http_status,
    "fetch_robots_txt": fetch_robots_txt,
    "fetch_sitemap": fetch_sitemap,
    "run_pagespeed": run_pagespeed,
    "check_indexation": check_indexation,
    "analyze_onpage": analyze_onpage,
    "analyze_content": analyze_content,
    "analyze_geo_readiness": analyze_geo_readiness,
    "crawl_internal_links": crawl_internal_links,
    "audit_images": audit_images,
    "extract_structured_data": extract_structured_data,
    "analyze_international": analyze_international,
    "analyze_offpage": analyze_offpage,
    "take_screenshot": take_screenshot,
    "get_rendered_html": get_rendered_html,
    "generate_report": generate_report,
}


async def run_tool(name: str, tool_input: dict) -> str:
    fn = TOOL_REGISTRY.get(name)
    if fn is None:
        return json.dumps({"error": f"Unbekanntes Tool: {name}"})
    try:
        result = await fn(**tool_input)
        return json.dumps(_serializable(result), ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e), "tool": name})
