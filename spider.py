import scrapy
import asyncio
from scrapy.exceptions import DropItem


class ModernSpider(scrapy.Spider):
    name = 'modern'
    start_urls = ['http://quotes.toscrape.com']
    custom_settings = {
        'CONCURRENT_REQUESTS': 16,
        'DOWNLOAD_DELAY': 0.5,
    }

    async def parse(self, response):
        self.logger.info(f'Parsing: {response.url}')

        for quote in response.css('div.quote'):
            item = {
                'text': quote.css('span.text::text').get(),
                'author': quote.css('small.author::text').get(),
                'tags': quote.css('div.tags a.tag::text').getall(),
            }

            if item['text'] and item['author']:
                yield item
            else:
                self.logger.warning(f'Incomplete item: {item}')

        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)

    async def errback(self, failure):
        self.logger.error(f'Request failed: {failure.request.url}')
        self.logger.error(f'Error: {failure.value}')
