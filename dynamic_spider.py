from typing import Any, Dict, Generator, Optional

from scrapy import Request, Spider
from scrapy.http import Response

import config


class DynamicSpider(Spider):
    """Spider that uses Playwright to render JavaScript-heavy pages."""

    name = 'dynamic'

    custom_settings = {
        'DOWNLOAD_HANDLERS': {
            'http': 'scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler',
            'https': 'scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler',
        },
        'TWISTED_REACTOR': 'twisted.internet.asyncioreactor.AsyncioSelectorReactor',
    }

    def __init__(self, url: Optional[str] = None, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.start_urls = [url or config.DYNAMIC_START_URL]

    async def parse(self, response: Response) -> Generator[Dict[str, Any], None, None]:
        for quote in response.css('div.quote'):
            yield {
                'text': quote.css('span.text::text').get(),
                'author': quote.css('small.author::text').get(),
            }

        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield Request(
                response.urljoin(next_page),
                callback=self.parse,
                meta={'playwright': True},
            )
