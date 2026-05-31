from typing import Any, Dict, Generator, Optional

from scrapy import Request, Spider
from scrapy.http import Response

import config


class ModernSpider(Spider):
    name = 'modern'

    custom_settings = {
        'CONCURRENT_REQUESTS': 16,
        'DOWNLOAD_DELAY': 0.5,
    }

    def __init__(self, url: Optional[str] = None, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.start_urls = [url or config.DEFAULT_START_URL]

    async def parse(self, response: Response) -> Generator[Dict[str, Any], None, None]:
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

    async def errback(self, failure) -> None:
        self.logger.error(f'Request failed: {failure.request.url}')
        self.logger.error(f'Error: {failure.value}')
