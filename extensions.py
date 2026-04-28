import scrapy
from scrapy import signals
from scrapy.exceptions import NotConfigured


class StatsExtension:
    def __init__(self, stats):
        self.stats = stats

    @classmethod
    def from_crawler(cls, crawler):
        if not crawler.settings.getbool('STATS_ENABLED', True):
            raise NotConfigured

        ext = cls(crawler.stats)
        crawler.signals.connect(ext.spider_opened, signal=signals.spider_opened)
        crawler.signals.connect(ext.spider_closed, signal=signals.spider_closed)
        crawler.signals.connect(ext.item_scraped, signal=signals.item_scraped)
        crawler.signals.connect(ext.item_dropped, signal=signals.item_dropped)

        return ext

    def spider_opened(self, spider):
        spider.logger.info('Spider started')

    def spider_closed(self, spider, reason):
        stats = self.stats.get_stats()
        spider.logger.info(f'Spider closed: {reason}')
        spider.logger.info(f'Items scraped: {stats.get("item_scraped_count", 0)}')
        spider.logger.info(f'Items dropped: {stats.get("item_dropped_count", 0)}')
        spider.logger.info(f'Requests: {stats.get("downloader/request_count", 0)}')

    def item_scraped(self, item, spider):
        pass

    def item_dropped(self, item, spider, exception):
        spider.logger.warning(f'Item dropped: {exception}')
