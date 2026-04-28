import scrapy
from scrapy.crawler import CrawlerProcess
import json
import os


class XuexiArticleSpider(scrapy.Spider):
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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        os.makedirs('./test', exist_ok=True)

    def start_requests(self):
        yield scrapy.Request(
            'https://www.xuexi.cn/lgpage/detail/index.html?id=17478440677105407928&item_id=17478440677105407928',
            meta={'playwright': True, 'playwright_include_page': True},
            callback=self.parse
        )

    async def parse(self, response):
        page = response.meta['playwright_page']
        await page.wait_for_timeout(5000)

        content = await page.content()
        from scrapy.http import HtmlResponse
        response = HtmlResponse(url=page.url, body=content, encoding='utf-8')

        article = {
            'url': page.url,
            'title': response.css('h1::text, .title::text').get(),
            'author': response.css('.author::text, [class*="author"]::text').get(),
            'publish_time': response.css('.time::text, [class*="time"]::text, [class*="date"]::text').get(),
            'content': '\n'.join(response.css('p::text, .content p::text, article p::text').getall()),
        }

        await page.close()

        output_file = './test/article.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(article, f, ensure_ascii=False, indent=2)

        self.logger.info(f'标题: {article["title"]}')
        self.logger.info(f'内容长度: {len(article["content"])} 字符')
        yield article


if __name__ == '__main__':
    process = CrawlerProcess()
    process.crawl(XuexiArticleSpider)
    process.start()
