import asyncio
from scrapy import signals
from scrapy.http import HtmlResponse


class AsyncDownloaderMiddleware:
    @classmethod
    def from_crawler(cls, crawler):
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    async def spider_opened(self, spider):
        spider.logger.info('Downloader middleware initialized')

    async def process_request(self, request, spider):
        request.headers['User-Agent'] = 'Modern Scrapy Bot'
        return None

    async def process_response(self, request, response, spider):
        if response.status != 200:
            spider.logger.warning(f'Non-200 status: {response.status}')
        return response

    async def process_exception(self, request, exception, spider):
        spider.logger.error(f'Exception on {request.url}: {exception}')


class AsyncSpiderMiddleware:
    @classmethod
    def from_crawler(cls, crawler):
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    async def spider_opened(self, spider):
        spider.logger.info('Spider middleware initialized')

    async def process_spider_input(self, response, spider):
        return None

    async def process_spider_output(self, response, result, spider):
        async for item in result:
            yield item

    async def process_spider_exception(self, response, exception, spider):
        spider.logger.error(f'Spider exception: {exception}')
        return []
