import scrapy
import json
from urllib.parse import urlparse


class AutoSpider(scrapy.Spider):
    name = 'auto'

    def __init__(self, url=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not url:
            raise ValueError('需要 URL: scrapy crawl auto -a url=http://example.com')
        self.start_urls = [url]
        self.domain = urlparse(url).netloc
        self.tried_static = set()

    async def parse(self, response):
        if response.meta.get('playwright'):
            self.logger.info('使用浏览器渲染')
            yield from self.extract_content(response)
        else:
            if self.is_dynamic_page(response):
                self.logger.info('检测到动态页面，切换浏览器渲染')
                yield scrapy.Request(
                    response.url,
                    callback=self.parse,
                    meta={'playwright': True},
                    dont_filter=True
                )
            else:
                self.logger.info('静态页面，直接解析')
                yield from self.extract_content(response)

    def is_dynamic_page(self, response):
        body_text = response.text.lower()

        # 检查是否有大量 JS 框架标记
        js_indicators = [
            'react', 'vue', 'angular', 'ng-app',
            '__next', '_app', 'nuxt', 'gatsby'
        ]
        js_count = sum(1 for indicator in js_indicators if indicator in body_text)

        # 检查内容是否太少
        visible_text = ' '.join(response.css('body *::text').getall())
        if len(visible_text.strip()) < 100 and '<script' in body_text:
            return True

        # 检查是否有 JS 渲染标记
        if response.css('div[id*="root"], div[id*="app"]') and js_count > 0:
            return True

        return False

    async def extract_content(self, response):
        items = response.css('article, .item, .post, .product')

        if len(items) > 3:
            for item in items:
                yield {
                    'title': item.css('h1, h2, h3, .title::text').get(),
                    'link': item.css('a::attr(href)').get(),
                }
        else:
            yield {
                'url': response.url,
                'title': response.css('h1::text, title::text').get(),
                'content': ' '.join(response.css('p::text').getall()[:5]),
            }
