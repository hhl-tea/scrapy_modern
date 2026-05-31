BOT_NAME = 'modern_scrapy'

SPIDER_MODULES = ['spider']
NEWSPIDER_MODULE = 'spider'

ROBOTSTXT_OBEY = False

CONCURRENT_REQUESTS = 32
DOWNLOAD_DELAY = 0.25
CONCURRENT_REQUESTS_PER_DOMAIN = 16
CONCURRENT_ITEMS = 100

DOWNLOADER_MIDDLEWARES = {
    'middleware.AsyncDownloaderMiddleware': 543,
    'middleware.QPSControlMiddleware': 542,
    'middleware.ProxyMiddleware': 100,
    'login_middleware.LoginCheckMiddleware': 544,
}

SPIDER_MIDDLEWARES = {
    'middleware.AsyncSpiderMiddleware': 543,
}

ITEM_PIPELINES = {
    'pipeline.ValidationPipeline': 100,
    'pipeline.CleaningPipeline': 200,
    'pipeline.CrossValidationPipeline': 250,
    'pipeline.AsyncStoragePipeline': 300,
}

TWISTED_REACTOR = 'twisted.internet.asyncioreactor.AsyncioSelectorReactor'

DOWNLOAD_HANDLERS = {
    'http': 'scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler',
    'https': 'scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler',
}

PLAYWRIGHT_LAUNCH_OPTIONS = {
    'headless': True,
    'timeout': 30000,
}

# 浏览器连接复用
PLAYWRIGHT_BROWSER_TYPE = 'chromium'
PLAYWRIGHT_MAX_CONTEXTS = 8
PLAYWRIGHT_MAX_PAGES_PER_CONTEXT = 4

# HTTP 连接复用
REACTOR_THREADPOOL_MAXSIZE = 20
DNS_TIMEOUT = 60
DOWNLOAD_TIMEOUT = 180

LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s [%(name)s] %(levelname)s: %(message)s'

HTTPCACHE_ENABLED = False
TELNETCONSOLE_ENABLED = False

REQUEST_FINGERPRINTER_IMPLEMENTATION = '2.7'

DUPEFILTER_CLASS = 'dupefilter.CustomDupeFilter'
DUPEFILTER_DEBUG = True

# Proxy settings (optional)
# PROXY_API_URL = 'https://dps.kdlapi.com/api/getdps/?orderid=your_orderid&num=10&pt=1&dedup=1&sep=1'
# PROXY_USERNAME = 'your_username'
# PROXY_PASSWORD = 'your_password'
# PROXY_POOL_SIZE = 20
