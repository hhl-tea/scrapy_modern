from typing import Any, Dict, Generator, Optional
from urllib.parse import urlparse

from scrapy import Request, Spider
from scrapy.http import Response


class AutoSpider(Spider):
    name = 'auto'

    def __init__(self, url: Optional[str] = None, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        if not url:
            raise ValueError('需要 URL: scrapy crawl auto -a url=http://example.com')
        self.start_urls = [url]
        self.domain = urlparse(url).netloc

    async def parse(self, response: Response) -> Generator[Dict[str, Any], None, None]:
        if response.meta.get('playwright'):
            self.logger.info('使用浏览器渲染')
            items = await self.extract_content(response)
            for item in items:
                yield item
        else:
            if self.is_dynamic_page(response):
                self.logger.info('检测到动态页面，切换浏览器渲染')
                yield Request(
                    response.url,
                    callback=self.parse,
                    meta={'playwright': True},
                    dont_filter=True,
                )
            else:
                self.logger.info('静态页面，直接解析')
                items = await self.extract_content(response)
                for item in items:
                    yield item

    def is_dynamic_page(self, response: Response) -> bool:
        body_text = response.text.lower()

        js_indicators = [
            'react', 'vue', 'angular', 'ng-app',
            '__next', '_app', 'nuxt', 'gatsby',
        ]
        js_count = sum(1 for indicator in js_indicators if indicator in body_text)

        visible_text = ' '.join(response.css('body *::text').getall())
        if len(visible_text.strip()) < 100 and '<script' in body_text:
            return True

        if response.css('div[id*="root"], div[id*="app"]') and js_count > 0:
            return True

        return False

    async def extract_content(self, response: Response) -> List[Dict[str, Optional[str]]]:
        items = response.css('article, .item, .post, .product')

        if len(items) > 3:
            results = []
            for item in items:
                results.append({
                    'title': item.css('h1, h2, h3, .title::text').get(),
                    'link': item.css('a::attr(href)').get(),
                })
            return results
        else:
            return [{
                'url': response.url,
                'title': response.css('h1::text, title::text').get(),
                'content': ' '.join(response.css('p::text').getall()[:5]),
            }]
