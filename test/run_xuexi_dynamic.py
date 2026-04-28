import scrapy
from scrapy.crawler import CrawlerProcess
import json
import os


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
        await page.wait_for_timeout(5000)

        # 等待内容加载
        try:
            await page.wait_for_selector('article, .article, .content', timeout=10000)
        except:
            pass

        # 重新获取渲染后的内容
        content = await page.content()
        from scrapy.http import HtmlResponse
        response = HtmlResponse(url=response.url, body=content, encoding='utf-8')

        # 保存完整 HTML 用于调试
        with open('./test/full_page.html', 'w', encoding='utf-8') as f:
            f.write(content)

        # 尝试多种选择器
        article = {
            'url': response.url,
            'title': response.css('h1::text, .title::text, title::text').get(),
            'content': '\n'.join(response.css('p::text, article p::text, .content p::text, div.content p::text').getall()),
            'all_text': response.css('body *::text').getall()[:50],
        }

        await page.close()

        output_file = './test/article.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(article, f, ensure_ascii=False, indent=2)

        self.logger.info(f'已保存到: {output_file}')
        self.logger.info(f'标题: {article["title"]}')
        self.logger.info(f'内容长度: {len(article["content"])} 字符')

        yield article


if __name__ == '__main__':
    process = CrawlerProcess()
    process.crawl(XuexiDynamicSpider)
    process.start()
