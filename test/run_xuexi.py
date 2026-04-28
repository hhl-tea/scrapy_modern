import scrapy
from scrapy.crawler import CrawlerProcess
import json
import os


class XuexiSpider(scrapy.Spider):
    name = 'xuexi_test'
    start_urls = ['https://www.xuexi.cn/xxqg.html?id=a2543113741d4a2285f86f88f0afd87f']

    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'ROBOTSTXT_OBEY': False,
        'LOG_LEVEL': 'INFO',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        os.makedirs('./test', exist_ok=True)

    async def parse(self, response):
        article = {
            'url': response.url,
            'title': response.css('h1::text, .title::text, title::text').get(),
            'content': self.extract_content(response),
            'all_text': ' '.join(response.css('body *::text').getall())[:1000],
        }

        output_file = './test/article.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(article, f, ensure_ascii=False, indent=2)

        self.logger.info(f'已保存到: {output_file}')
        self.logger.info(f'标题: {article["title"]}')
        yield article

    def extract_content(self, response):
        paragraphs = response.css('p::text, article p::text, .content p::text').getall()
        if paragraphs:
            return '\n'.join([p.strip() for p in paragraphs if p.strip()])
        return ''


if __name__ == '__main__':
    process = CrawlerProcess()
    process.crawl(XuexiSpider)
    process.start()
