from __future__ import annotations
from typing import Any
from pydantic import BaseModel, Field


class FetchPageResult(BaseModel):
    url: str
    final_url: str
    status_code: int
    html: str
    headers: dict[str, str]
    redirect_chain: list[str] = Field(default_factory=list)
    load_time_ms: int = 0


class HttpStatusResult(BaseModel):
    url: str
    status_code: int
    redirect_to: str | None = None


class RobotsTxtResult(BaseModel):
    robots_url: str
    raw_content: str
    disallowed_paths: list[str]
    sitemap_urls: list[str]
    crawl_delay: int | None = None
    is_accessible: bool = True


class SitemapResult(BaseModel):
    sitemap_url: str
    urls: list[str]
    total_count: int
    has_images: bool = False
    has_news: bool = False
    has_video: bool = False
    last_modified: str | None = None


class PageSpeedResult(BaseModel):
    url: str
    strategy: str
    performance_score: int
    fcp_ms: float | None = None
    lcp_ms: float | None = None
    cls: float | None = None
    fid_ms: float | None = None
    ttfb_ms: float | None = None
    opportunities: list[dict[str, Any]] = Field(default_factory=list)
    diagnostics: list[dict[str, Any]] = Field(default_factory=list)
    data_source: str = "lighthouse"  # "lighthouse" | "crux" | "unavailable"


class IndexationResult(BaseModel):
    url: str
    meta_robots: str | None = None
    x_robots_tag: str | None = None
    canonical_url: str | None = None
    is_noindex: bool = False
    is_nofollow: bool = False


class TitleInfo(BaseModel):
    text: str
    length: int
    is_optimal_length: bool  # 50-60 chars


class MetaDescriptionInfo(BaseModel):
    text: str | None
    length: int
    is_optimal_length: bool  # 120-160 chars


class OnPageResult(BaseModel):
    url: str
    title: TitleInfo | None = None
    meta_description: MetaDescriptionInfo | None = None
    h1_tags: list[str] = Field(default_factory=list)
    h2_tags: list[str] = Field(default_factory=list)
    h3_tags: list[str] = Field(default_factory=list)
    url_depth: int = 0
    url_has_params: bool = False
    url_slug_words: list[str] = Field(default_factory=list)
    word_count: int = 0
    has_canonical: bool = False
    canonical_is_self: bool = False
    lang_attribute: str | None = None


class EEATSignals(BaseModel):
    has_author_name: bool = False
    has_author_bio: bool = False
    has_publication_date: bool = False
    has_update_date: bool = False
    external_links_count: int = 0
    sources_cited: bool = False
    has_about_page_link: bool = False
    has_contact_link: bool = False
    has_impressum: bool = False


class GEOReadiness(BaseModel):
    has_summary_at_top: bool = False
    has_numbered_lists: bool = False
    has_definition_sections: bool = False
    has_faq_section: bool = False
    has_table: bool = False
    direct_answer_patterns: list[str] = Field(default_factory=list)
    citable_statement_count: int = 0
    avg_paragraph_length_words: float = 0.0


class ContentResult(BaseModel):
    url: str
    word_count: int
    paragraph_count: int
    reading_time_minutes: float
    keyword_density: dict[str, float] = Field(default_factory=dict)
    duplicate_fingerprint: str = ""
    eeat: EEATSignals = Field(default_factory=EEATSignals)
    geo: GEOReadiness = Field(default_factory=GEOReadiness)
    has_structured_headings: bool = False
    text_to_html_ratio: float = 0.0


class InternalLink(BaseModel):
    from_url: str
    to_url: str
    anchor_text: str
    is_broken: bool = False
    status_code: int | None = None


class InternalLinksResult(BaseModel):
    start_url: str
    pages_crawled: int
    total_internal_links: int
    unique_internal_urls: int
    internal_links: list[InternalLink] = Field(default_factory=list)
    broken_links: list[dict[str, Any]] = Field(default_factory=list)
    orphan_candidates: list[str] = Field(default_factory=list)
    max_click_depth: int = 0
    avg_click_depth: float = 0.0
    pages_by_depth: dict[int, list[str]] = Field(default_factory=dict)


class ImageInfo(BaseModel):
    src: str
    alt: str | None = None
    has_alt: bool = False
    alt_is_empty: bool = False
    alt_is_descriptive: bool = False
    format: str = ""
    filename: str = ""
    is_webp: bool = False
    estimated_size_kb: float | None = None
    width: int | None = None
    height: int | None = None
    is_lazy_loaded: bool = False
    is_decorative: bool = False


class ImagesResult(BaseModel):
    url: str
    total_images: int
    images_without_alt: int
    images_with_empty_alt: int
    webp_count: int
    webp_percentage: float
    images: list[ImageInfo] = Field(default_factory=list)


class StructuredDataResult(BaseModel):
    url: str
    json_ld: list[dict[str, Any]] = Field(default_factory=list)
    microdata: list[dict[str, Any]] = Field(default_factory=list)
    rdfa: list[dict[str, Any]] = Field(default_factory=list)
    opengraph: dict[str, Any] = Field(default_factory=dict)
    twitter_card: dict[str, Any] = Field(default_factory=dict)
    schema_types: list[str] = Field(default_factory=list)
    rich_snippet_eligible: list[str] = Field(default_factory=list)
    has_any_schema: bool = False
    schema_validation: list[dict[str, Any]] = Field(default_factory=list)


class HreflangTag(BaseModel):
    lang: str
    href: str
    is_self_referencing: bool = False


class InternationalResult(BaseModel):
    url: str
    hreflang_tags: list[HreflangTag] = Field(default_factory=list)
    has_hreflang: bool = False
    detected_language: str = ""
    domain_type: str = ""  # ccTLD / gTLD / subdirectory / subdomain
    tld: str = ""
    registered_domain: str = ""
    language_in_url_path: bool = False
    country_in_url_path: bool = False


class OffPageResult(BaseModel):
    brand_query: str
    trend_data: list[dict[str, Any]] = Field(default_factory=list)
    trend_summary: str = ""
    note: str = "Vollständige Backlink-Analyse erfordert kostenpflichtige Tools (Ahrefs, SEMrush, Moz)."


class ScreenshotResult(BaseModel):
    url: str
    screenshot_path: str
    viewport_width: int
    viewport_height: int
    page_title: str = ""


class RenderedHtmlResult(BaseModel):
    url: str
    html: str
    js_errors: list[str] = Field(default_factory=list)
    console_logs: list[str] = Field(default_factory=list)
    load_time_ms: int = 0


class SecurityResult(BaseModel):
    url: str
    is_https: bool
    http_redirects_to_https: bool
    hsts_present: bool
    hsts_max_age: int | None = None
    csp_present: bool
    x_frame_options: str | None = None
    x_content_type_options: bool = False
    referrer_policy: str | None = None
    security_score: int = 0
    issues: list[str] = Field(default_factory=list)


class RedirectChainResult(BaseModel):
    start_url: str
    final_url: str
    chain: list[dict[str, Any]] = Field(default_factory=list)
    chain_length: int = 0
    has_http_to_https: bool = False
    has_www_to_nonwww: bool | None = None
    has_nonwww_to_www: bool | None = None
    has_redirect_loop: bool = False
    issues: list[str] = Field(default_factory=list)


class MobileResult(BaseModel):
    url: str
    has_viewport_meta: bool = False
    viewport_content: str | None = None
    viewport_is_correct: bool = False
    has_mobile_stylesheet: bool = False
    tap_target_issues: int = 0
    font_size_issues: int = 0
    mobile_screenshot_path: str | None = None
    mobile_score: int = 0
    issues: list[str] = Field(default_factory=list)


class ReportResult(BaseModel):
    report_path: str
    pdf_path: str | None = None
    word_count: int
    sections: list[str]
