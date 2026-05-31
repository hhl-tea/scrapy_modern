import json
from typing import Any, Dict, Generator, Iterator, Optional, Union
from urllib.parse import urlparse

from scrapy import Request, Spider
from scrapy.http import Response


class SmartSpider(Spider):
    """Smart spider that auto-detects page type (API, list, detail) and parses accordingly."""

    name = 'smart'

    def __init__(self, url: Optional[str] = None, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        if not url:
            raise ValueError('需要提供 URL: scrapy crawl smart -a url=http://example.com')
        self.start_urls = [url]
        self.domain = urlparse(url).netloc

    async def parse(self, response: Response) -> Generator[Dict[str, Any], None, None]:
        self.logger.info(f'分析页面类型: {response.url}')

        if self.is_api_response(response):
            self.logger.info('检测到 API 接口')
            async for item in self.parse_api(response):
                yield item
        elif self.is_login_required(response):
            self.logger.warning('需要登录，跳过')
        elif self.is_list_page(response):
            self.logger.info('检测到列表页')
            async for item in self.parse_list(response):
                yield item
        else:
            self.logger.info('检测到详情页')
            async for item in self.parse_detail(response):
                yield item

    @staticmethod
    def is_api_response(response: Response) -> bool:
        ct = response.headers.get(b'Content-Type', b'')
        if ct.startswith(b'application/json'):
            return True
        try:
            json.loads(response.text)
            return True
        except (json.JSONDecodeError, ValueError):
            return False

    @staticmethod
    def is_login_required(response: Response) -> bool:
        return response.status in (401, 403) or \
               bool(response.css('form input[name="username"]')) or \
               'login' in response.url.lower()

    @staticmethod
    def is_list_page(response: Response) -> bool:
        items = response.css('article, .item, .post, .product, li.list-item')
        return len(items) > 3

    async def parse_api(self, response: Response) -> Generator[Dict[str, Any], None, None]:
        data = json.loads(response.text)
        if isinstance(data, list):
            for item in data:
                yield item
        elif isinstance(data, dict):
            if 'data' in data:
                for item in self.parse_api_data(data['data']):
                    yield item
            else:
                yield data

    @staticmethod
    def parse_api_data(data: Union[Dict[str, Any], List[Dict[str, Any]]]) -> Iterator[Dict[str, Any]]:
        if isinstance(data, list):
            yield from data
        else:
            yield data

    async def parse_list(self, response: Response) -> Generator[Dict[str, Any], None, None]:
        items = response.css('article, .item, .post, .product, li.list-item')

        for item in items:
            title = item.css('h1, h2, h3, h4, .title, .name::text').get()
            link = item.css('a::attr(href)').get()
            desc = item.css('p, .desc, .description::text').get()

            if title:
                yield {
                    'title': title.strip() if title else None,
                    'link': response.urljoin(link) if link else None,
                    'description': desc.strip() if desc else None,
                }

            if link and self.domain in urlparse(response.urljoin(link)).netloc:
                yield response.follow(link, callback=self.parse_detail)

        next_page = response.css('a.next, .pagination a[rel="next"]::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    @staticmethod
    async def parse_detail(response: Response) -> Generator[Dict[str, Optional[str]], None, None]:
        title = response.css('h1::text, .title::text').get()
        content = ' '.join(response.css('article p::text, .content p::text').getall())

        yield {
            'url': response.url,
            'title': title.strip() if title else None,
            'content': content.strip() if content else None,
        }
