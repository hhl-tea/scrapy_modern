from typing import Any, Dict, Generator, Optional

from scrapy import Request, Spider

import config


class AjaxSpider(Spider):
    """Crawl a paginated JSON API endpoint."""

    name = 'ajax'

    def __init__(self, url: Optional[str] = None, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._base_url: str = url or config.AJAX_BASE_URL

    def start_requests(self) -> Generator[Request, None, None]:
        yield Request(f'{self._base_url}?page=1', callback=self.parse_api)

    async def parse_api(self, response) -> Generator[Dict[str, Any], None, None]:
        data = response.json()

        for quote in data.get('quotes', []):
            yield {
                'text': quote.get('text'),
                'author': quote.get('author', {}).get('name'),
                'tags': quote.get('tags', []),
            }

        if data.get('has_next'):
            next_page = data.get('page') + 1
            yield Request(
                f'{self._base_url}?page={next_page}',
                callback=self.parse_api,
            )
