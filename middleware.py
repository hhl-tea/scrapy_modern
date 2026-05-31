import asyncio
import logging
import random
import time
from collections import deque
from typing import Any, Deque, Dict, List, Optional

from scrapy import Request, Spider
from scrapy.http import HtmlResponse, Response
from scrapy.utils.http import basic_auth_header
from scrapy import signals

import config


class AsyncDownloaderMiddleware:
    """Async downloader middleware with User-Agent rotation."""

    DEFAULT_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
    ]

    @classmethod
    def from_crawler(cls, crawler) -> 'AsyncDownloaderMiddleware':
        s = cls()
        s.crawler = crawler
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    async def spider_opened(self, spider: Spider) -> None:
        spider.logger.info('AsyncDownloaderMiddleware initialized')

    async def process_request(self, request: Request, spider: Spider) -> None:
        ua = self.crawler.settings.get('USER_AGENT')
        if not ua:
            ua = random.choice(self.USER_AGENTS)
        request.headers[b'User-Agent'] = ua
        return None

    async def process_response(self, request: Request, response: Response, spider: Spider) -> Response:
        if response.status != 200:
            spider.logger.warning(f'Non-200 status: {response.status} on {request.url}')
        return response

    async def process_exception(self, request: Request, exception: Exception, spider: Spider) -> None:
        spider.logger.error(f'Exception on {request.url}: {exception}')
        return None


class QPSControlMiddleware:
    """Dynamically adjust concurrency based on response times and error rates.

    Updates Scrapy's CONCURRENT_REQUESTS setting periodically to rate-limit
    when the target server shows signs of overload.
    """

    def __init__(self) -> None:
        self.min_concurrent: int = 4
        self.max_concurrent: int = 32
        self.current_concurrent: int = 16
        self.response_times: Deque[float] = deque(maxlen=50)
        self.error_count: int = 0
        self.total_count: int = 0
        self.last_adjust_time: float = time.time()
        self.adjust_interval: float = 30.0
        self.crawler: Any = None
        self.logger: Optional[logging.Logger] = None

    @classmethod
    def from_crawler(cls, crawler) -> 'QPSControlMiddleware':
        s = cls()
        s.crawler = crawler
        s.logger = logging.getLogger(s.__class__.__name__)
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    async def spider_opened(self, spider: Spider) -> None:
        engine = self.crawler.engine
        # Apply the initial concurrency to the downloader slot
        if hasattr(engine, 'downloader') and hasattr(engine.downloader, 'slots'):
            for slot in engine.downloader.slots.values():
                slot.concurrency = self.current_concurrent
        spider.logger.info(f'QPSControl initialized: concurrent={self.current_concurrent}')

    async def process_response(self, request: Request, response: Response, spider: Spider) -> Response:
        self.total_count += 1
        elapsed = response.meta.get('download_latency', 0)
        self.response_times.append(elapsed)

        if response.status >= 400:
            self.error_count += 1

        self._maybe_adjust_concurrency(spider)
        return response

    async def process_exception(self, request: Request, exception: Exception, spider: Spider) -> None:
        self.total_count += 1
        self.error_count += 1
        return None

    def _maybe_adjust_concurrency(self, spider: Spider) -> None:
        now = time.time()
        if now - self.last_adjust_time < self.adjust_interval:
            return

        self.last_adjust_time = now

        if not self.response_times:
            return

        avg_time = sum(self.response_times) / len(self.response_times)
        error_rate = self.error_count / max(self.total_count, 1)

        old_concurrent = self.current_concurrent

        if error_rate > 0.1 or avg_time > 2.0:
            self.current_concurrent = max(self.min_concurrent, int(self.current_concurrent * 0.8))
            self.logger.warning(
                f'QPS reduced: {old_concurrent} -> {self.current_concurrent} '
                f'(error_rate={error_rate:.2%}, avg_time={avg_time:.2f}s)'
            )
        elif error_rate < 0.02 and avg_time < 0.5:
            self.current_concurrent = min(self.max_concurrent, int(self.current_concurrent * 1.2))
            self.logger.info(
                f'QPS increased: {old_concurrent} -> {self.current_concurrent} '
                f'(error_rate={error_rate:.2%}, avg_time={avg_time:.2f}s)'
            )

        self.error_count = 0
        self.total_count = 0

        # Actually apply concurrency to the downloader slot
        try:
            engine = self.crawler.engine
            if hasattr(engine, 'downloader') and hasattr(engine.downloader, 'slots'):
                for slot in engine.downloader.slots.values():
                    slot.concurrency = self.current_concurrent
        except AttributeError:
            # Engine not fully initialized yet
            pass


class AsyncSpiderMiddleware:
    """Async spider middleware base."""

    @classmethod
    def from_crawler(cls, crawler) -> 'AsyncSpiderMiddleware':
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    async def spider_opened(self, spider: Spider) -> None:
        spider.logger.info('AsyncSpiderMiddleware initialized')

    async def process_spider_input(self, response: Response, spider: Spider) -> None:
        return None

    async def process_spider_output(self, response: Response, result, spider: Spider):
        async for item in result:
            yield item

    async def process_spider_exception(self, response: Response, exception: Exception, spider: Spider) -> List[Any]:
        spider.logger.error(f'Spider exception: {exception}')
        return []


class ProxyMiddleware:
    """Proxy pool middleware with auto-refresh.

    Manages a rotating pool of proxies fetched from an API endpoint.
    Always returns a middleware instance; checks are done at request time.
    """

    def __init__(self) -> None:
        self.proxies: Deque[str] = deque()
        self.max_pool: int = 20
        self.api_url: Optional[str] = None
        self.username: Optional[str] = None
        self.password: Optional[str] = None
        self.crawler: Any = None
        self.logger: Optional[logging.Logger] = None

    @classmethod
    def from_crawler(cls, crawler) -> 'ProxyMiddleware':
        s = cls()
        s.crawler = crawler
        s.logger = logging.getLogger(s.__class__.__name__)
        s.api_url = config.PROXY_API_URL
        s.username = config.PROXY_USERNAME
        s.password = config.PROXY_PASSWORD
        s.max_pool = config.PROXY_POOL_SIZE
        if s.api_url:
            crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s  # Always return instance; process_request handles the disabled state

    async def spider_opened(self, spider: Spider) -> None:
        await self.refresh_proxies()

    async def refresh_proxies(self) -> None:
        """Fetch proxies from the API asynchronously."""
        if not self.api_url:
            return
        try:
            import httpx
            async with httpx.AsyncClient() as client:
                resp = await client.get(self.api_url, timeout=10.0)
                resp.raise_for_status()
                raw = resp.text.strip()
                if raw:
                    self.proxies = deque(raw.split('\n'))
            self.logger.info(f'Proxy pool refreshed: {len(self.proxies)} proxies')
        except ImportError:
            # Fallback: run requests.get in a thread pool to avoid blocking
            import requests
            loop = asyncio.get_event_loop()
            resp = await loop.run_in_executor(
                None, lambda: requests.get(self.api_url, timeout=10)
            )
            self.proxies = deque(resp.text.strip().split('\n'))
            self.logger.info(f'Proxy pool refreshed (sync fallback): {len(self.proxies)} proxies')
        except Exception as e:
            self.logger.error(f'Failed to refresh proxies: {e}')

    def get_proxy(self) -> Optional[str]:
        """Pop the next proxy from the pool (O(1) via deque)."""
        if not self.proxies:
            return None
        proxy = self.proxies.popleft()
        # Re-add to the end for rotation
        self.proxies.append(proxy)
        if self.username and self.password:
            return f'http://{self.username}:{self.password}@{proxy}'
        return f'http://{proxy}'

    async def process_request(self, request: Request, spider: Spider) -> None:
        if not self.api_url or not self.proxies:
            return None
        proxy = self.get_proxy()
        if proxy:
            request.meta['proxy'] = proxy
            if self.username and self.password:
                request.headers['Proxy-Authorization'] = basic_auth_header(self.username, self.password)
        return None

    async def process_response(self, request: Request, response: Response, spider: Spider) -> Response:
        return response

    async def process_exception(self, request: Request, exception: Exception, spider: Spider) -> None:
        if 'proxy' in request.meta:
            spider.logger.warning(f'Proxy failed: {request.meta["proxy"]}')
            # Remove the failed proxy from rotation
            failed = request.meta.get('proxy', '')
            if failed and self.username and self.password:
                # Strip auth prefix if present
                parts = failed.rsplit('@', 1)
                failed_clean = parts[-1] if len(parts) > 1 else failed
                if failed_clean in self.proxies:
                    self.proxies.remove(failed_clean)
        return None
