import json
import os
from typing import Any, Dict, Generator, Optional

import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.http import HtmlResponse, Response
from scrapy.utils.project import get_project_settings

import config


class XuexiArticleSpider(scrapy.Spider):
    """Spider that uses Playwright to render and extract a Xuexi article.

    URL and output path are read from config.py or passed as CLI args.
    """

    name = 'xuexi_article'

    custom_settings = {
        'DOWNLOAD_HANDLERS': {
            'http': 'scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler',
            'https': 'scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler',
        },
        'TWISTED_REACTOR': 'twisted.internet.asyncioreactor.AsyncioSelectorReactor',
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'ROBOTSTXT_OBEY': False,
        'LOG_LEVEL': 'INFO',
    }

    def __init__(self, url: Optional[str] = None, output: Optional[str] = None, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._article_url = url or getattr(config, 'XUEXI_ARTICLE_URL', None) \
            or 'https://www.xuexi.cn/lgpage/detail/index.html?id=17478440677105407928&item_id=17478440677105407928'
        self._output_file = output or getattr(config, 'XUEXI_OUTPUT_FILE', None) \
            or './test/article.json'
        os.makedirs(os.path.dirname(self._output_file) or '.', exist_ok=True)

    def start_requests(self) -> Generator[scrapy.Request, None, None]:
        yield scrapy.Request(
            self._article_url,
            meta={'playwright': True, 'playwright_include_page': True},
            callback=self.parse,
        )

    async def parse(self, response: Response) -> Generator[Dict[str, Any], None, None]:
        page = response.meta['playwright_page']
        await page.wait_for_timeout(5000)

        content = await page.content()
        html_resp = HtmlResponse(url=page.url, body=content, encoding='utf-8')

        article = {
            'url': page.url,
            'title': html_resp.css('h1::text, .title::text').get(),
            'author': html_resp.css('.author::text, [class*="author"]::text').get(),
            'publish_time': html_resp.css(
                '.time::text, [class*="time"]::text, [class*="date"]::text'
            ).get(),
            'content': '\n'.join(
                html_resp.css('p::text, .content p::text, article p::text').getall()
            ),
        }

        await page.close()

        with open(self._output_file, 'w', encoding='utf-8') as f:
            json.dump(article, f, ensure_ascii=False, indent=2)

        self.logger.info(f'标题: {article["title"]}')
        self.logger.info(f'内容长度: {len(article["content"])} 字符')
        yield article


if __name__ == '__main__':
    process = CrawlerProcess(get_project_settings())
    process.crawl(XuexiArticleSpider)
    process.start()
