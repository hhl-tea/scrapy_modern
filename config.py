"""Application configuration.

All project-level config values live here rather than in Scrapy's settings.py.
Values can be overridden via environment variables where appropriate.
"""

import os
from typing import Dict, List, Optional


# ── Spider URLs ──────────────────────────────────────────────
DEFAULT_START_URL: str = 'http://quotes.toscrape.com'
DYNAMIC_START_URL: str = 'https://quotes.toscrape.com/js/'
LOGIN_START_URL: str = 'http://quotes.toscrape.com/login'
AJAX_BASE_URL: str = 'https://quotes.toscrape.com/api/quotes'

# ── Output ────────────────────────────────────────────────────
OUTPUT_FILE: str = 'quotes.jsonl'
OUTPUT_DIR: str = 'output'

# ── Login credentials (from environment, with fallback) ───────
LOGIN_USERNAME: str = os.environ.get('LOGIN_USERNAME', '')
LOGIN_PASSWORD: str = os.environ.get('LOGIN_PASSWORD', '')

# ── Xuexi article spider ─────────────────────────────────────
# XUEXI_ARTICLE_URL: str = 'https://www.xuexi.cn/...'
# XUEXI_OUTPUT_FILE: str = './test/article.json'
# XUEXI_DEBUG_HTML: str = './test/full_page.html'

# ── Proxy (optional, also configurable via settings.py) ───────
PROXY_API_URL: Optional[str] = None          # e.g. 'https://dps.kdlapi.com/...'
PROXY_USERNAME: Optional[str] = None
PROXY_PASSWORD: Optional[str] = None
PROXY_POOL_SIZE: int = 20
