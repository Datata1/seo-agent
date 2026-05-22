import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY: str = os.environ.get("ANTHROPIC_API_KEY", "")
PAGESPEED_API_KEY: str = os.environ.get("PAGESPEED_API_KEY", "")

PLAYWRIGHT_HEADLESS: bool = os.environ.get("PLAYWRIGHT_HEADLESS", "true").lower() == "true"
PLAYWRIGHT_TIMEOUT_MS: int = int(os.environ.get("PLAYWRIGHT_TIMEOUT_MS", "30000"))

MAX_CRAWL_PAGES: int = int(os.environ.get("MAX_CRAWL_PAGES", "50"))
MAX_IMAGES_TO_CHECK: int = int(os.environ.get("MAX_IMAGES_TO_CHECK", "100"))

# HTTP client defaults
HTTP_TIMEOUT: int = 20
HTTP_HEADERS: dict = {
    "User-Agent": "SEO-Agent/1.0 (university research; +https://github.com/seo-agent)",
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
}

# PageSpeed Insights API endpoint
PAGESPEED_API_URL = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"

# Claude model
CLAUDE_MODEL = "claude-sonnet-4-6"
CLAUDE_MAX_TOKENS = 8192
