import json
import os
from typing import Any, Dict, Generator, Optional

import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.http import HtmlResponse, Response
from scrapy.utils.project import get_project_settings

import config


class XuexiDynamicSpider(scrapy.Spider):
    name = 'xuexi_dynamic'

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
            or 'https://www.xuexi.cn/xxqg.html?id=a2543113741d4a2285f86f88f0afd87f'
        self._output_file = output or getattr(config, 'XUEXI_OUTPUT_FILE', None) \
            or './test/article.json'
        self._debug_html = getattr(config, 'XUEXI_DEBUG_HTML', None) or './test/full_page.html'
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

        try:
            await page.wait_for_selector('article, .article, .content', timeout=10000)
        except Exception:
            pass

        content = await page.content()
        html_resp = HtmlResponse(url=response.url, body=content, encoding='utf-8')

        with open(self._debug_html, 'w', encoding='utf-8') as f:
            f.write(content)

        article = {
            'url': response.url,
            'title': html_resp.css('h1::text, .title::text, title::text').get(),
            'content': '\n'.join(
                html_resp.css('p::text, article p::text, .content p::text, div.content p::text').getall()
            ),
            'all_text': html_resp.css('body *::text').getall()[:50],
        }

        await page.close()

        with open(self._output_file, 'w', encoding='utf-8') as f:
            json.dump(article, f, ensure_ascii=False, indent=2)

        self.logger.info(f'已保存到: {self._output_file}')
        self.logger.info(f'标题: {article["title"]}')
        self.logger.info(f'内容长度: {len(article["content"])} 字符')

        yield article


if __name__ == '__main__':
    process = CrawlerProcess(get_project_settings())
    process.crawl(XuexiDynamicSpider)
    process.start()
