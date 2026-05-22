from __future__ import annotations
import extruct
from bs4 import BeautifulSoup
from ..models import StructuredDataResult
from .http_tools import fetch_page

_REQUIRED_FIELDS: dict[str, list[str]] = {
    "Article":          ["headline", "author", "datePublished"],
    "NewsArticle":      ["headline", "author", "datePublished", "image"],
    "BlogPosting":      ["headline", "author", "datePublished"],
    "Organization":     ["name", "url"],
    "LocalBusiness":    ["name", "address", "telephone"],
    "Product":          ["name", "offers"],
    "FAQPage":          ["mainEntity"],
    "BreadcrumbList":   ["itemListElement"],
    "WebSite":          ["name", "url"],
    "Event":            ["name", "startDate", "location"],
    "Person":           ["name"],
    "Recipe":           ["name", "recipeIngredient", "recipeInstructions"],
    "VideoObject":      ["name", "description", "thumbnailUrl", "uploadDate"],
    "JobPosting":       ["title", "description", "hiringOrganization", "jobLocation"],
}


def _validate_schemas(json_ld: list[dict]) -> list[dict]:
    results: list[dict] = []
    for item in json_ld:
        raw_type = item.get("@type", "")
        types = raw_type if isinstance(raw_type, list) else [raw_type]
        for schema_type in types:
            required = _REQUIRED_FIELDS.get(schema_type)
            if required is None:
                continue
            present = [f for f in required if f in item]
            missing = [f for f in required if f not in item]
            results.append({
                "type": schema_type,
                "status": "valid" if not missing else "incomplete",
                "present_fields": present,
                "missing_fields": missing,
            })
    return results


# Schema types that qualify for rich snippets
_RICH_SNIPPET_TYPES = {
    "Article", "NewsArticle", "BlogPosting", "Product", "Review", "AggregateRating",
    "Recipe", "Event", "FAQPage", "HowTo", "BreadcrumbList", "Organization",
    "LocalBusiness", "Person", "WebSite", "WebPage", "VideoObject", "ImageObject",
    "JobPosting", "Course", "SoftwareApplication", "Book",
}


def _extract_schema_types(data: list[dict]) -> list[str]:
    types: list[str] = []
    for item in data:
        t = item.get("@type")
        if isinstance(t, list):
            types.extend(t)
        elif isinstance(t, str):
            types.append(t)
    return list(set(types))


async def extract_structured_data(url: str) -> StructuredDataResult:
    page = await fetch_page(url)

    try:
        extracted = extruct.extract(
            page.html,
            base_url=url,
            uniform=True,
            syntaxes=["json-ld", "microdata", "rdfa", "opengraph", "twitter"],
        )
    except Exception:
        extracted = {}

    json_ld = extracted.get("json-ld", [])
    microdata = extracted.get("microdata", [])
    rdfa = extracted.get("rdfa", [])
    og = extracted.get("opengraph", [{}])[0] if extracted.get("opengraph") else {}
    twitter = extracted.get("twitter", [{}])[0] if extracted.get("twitter") else {}

    all_types = (
        _extract_schema_types(json_ld)
        + _extract_schema_types(microdata)
        + _extract_schema_types(rdfa)
    )
    all_types = list(set(all_types))

    eligible = [t for t in all_types if t in _RICH_SNIPPET_TYPES]

    return StructuredDataResult(
        url=url,
        json_ld=json_ld,
        microdata=microdata,
        rdfa=rdfa,
        opengraph=og,
        twitter_card=twitter,
        schema_types=all_types,
        rich_snippet_eligible=eligible,
        has_any_schema=bool(json_ld or microdata or rdfa),
        schema_validation=_validate_schemas(json_ld),
    )
