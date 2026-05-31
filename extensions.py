from typing import Any, Dict

from scrapy import Spider, signals
from scrapy.exceptions import NotConfigured
from scrapy.statscollectors import StatsCollector


class StatsExtension:
    """Logs spider stats on open and close."""

    def __init__(self, stats: StatsCollector) -> None:
        self.stats = stats

    @classmethod
    def from_crawler(cls, crawler) -> 'StatsExtension':
        if not crawler.settings.getbool('STATS_ENABLED', True):
            raise NotConfigured

        ext = cls(crawler.stats)
        crawler.signals.connect(ext.spider_opened, signal=signals.spider_opened)
        crawler.signals.connect(ext.spider_closed, signal=signals.spider_closed)
        crawler.signals.connect(ext.item_scraped, signal=signals.item_scraped)
        crawler.signals.connect(ext.item_dropped, signal=signals.item_dropped)

        return ext

    def spider_opened(self, spider: Spider) -> None:
        spider.logger.info('Spider started')

    def spider_closed(self, spider: Spider, reason: str) -> None:
        stats: Dict[str, Any] = self.stats.get_stats()
        spider.logger.info(f'Spider closed: {reason}')
        spider.logger.info(f'Items scraped: {stats.get("item_scraped_count", 0)}')
        spider.logger.info(f'Items dropped: {stats.get("item_dropped_count", 0)}')
        spider.logger.info(f'Requests: {stats.get("downloader/request_count", 0)}')

    def item_scraped(self, item: Dict[str, Any], spider: Spider) -> None:
        pass

    def item_dropped(self, item: Dict[str, Any], spider: Spider, exception: Exception) -> None:
        spider.logger.warning(f'Item dropped: {exception}')
