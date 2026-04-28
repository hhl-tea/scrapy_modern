import scrapy
from scrapy.crawler import CrawlerProcess
import json
import os


class XuexiAutoSpider(scrapy.Spider):
    name = 'xuexi_auto'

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
            'https://www.xuexi.cn/xxqg.html?id=a2543113741d4a2285f86f88f0afd87f',
            meta={'playwright': True, 'playwright_include_page': True},
            callback=self.parse
        )

    async def parse(self, response):
        page = response.meta['playwright_page']

        # 等待页面加载
        await page.wait_for_timeout(3000)

        # 查找并点击第一篇文章链接
        try:
            await page.click('a[href*="lgpage"], .article-link, article a, h3 a', timeout=5000)
            await page.wait_for_timeout(3000)

            # 获取文章内容
            content = await page.content()
            from scrapy.http import HtmlResponse
            article_response = HtmlResponse(url=page.url, body=content, encoding='utf-8')

            article = {
                'url': page.url,
                'title': article_response.css('h1::text, .title::text').get(),
                'content': '\n'.join(article_response.css('p::text').getall()),
                'author': article_response.css('.author::text').get(),
            }

        except Exception as e:
            self.logger.error(f'点击失败: {e}')
            article = {
                'url': response.url,
                'error': str(e),
                'content': '未找到文章链接'
            }

        await page.close()

        output_file = './test/article.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(article, f, ensure_ascii=False, indent=2)

        self.logger.info(f'已保存到: {output_file}')
        yield article


if __name__ == '__main__':
    process = CrawlerProcess()
    process.crawl(XuexiAutoSpider)
    process.start()
