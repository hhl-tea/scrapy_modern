import json
import os
from typing import Any, Dict, Generator, Optional

import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.http import Response
from scrapy.utils.project import get_project_settings

import config


class XuexiSpider(scrapy.Spider):
    name = 'xuexi_test'

    custom_settings = {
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
        os.makedirs(os.path.dirname(self._output_file) or '.', exist_ok=True)
        self.start_urls = [self._article_url]

    async def parse(self, response: Response) -> Generator[Dict[str, Any], None, None]:
        article = {
            'url': response.url,
            'title': response.css('h1::text, .title::text, title::text').get(),
            'content': self.extract_content(response),
            'all_text': ' '.join(response.css('body *::text').getall())[:1000],
        }

        with open(self._output_file, 'w', encoding='utf-8') as f:
            json.dump(article, f, ensure_ascii=False, indent=2)

        self.logger.info(f'已保存到: {self._output_file}')
        self.logger.info(f'标题: {article["title"]}')
        yield article

    @staticmethod
    def extract_content(response: Response) -> str:
        paragraphs = response.css('p::text, article p::text, .content p::text').getall()
        if paragraphs:
            return '\n'.join(p.strip() for p in paragraphs if p.strip())
        return ''


if __name__ == '__main__':
    process = CrawlerProcess(get_project_settings())
    process.crawl(XuexiSpider)
    process.start()
