import scrapy
from abc import ABC, abstractmethod


class AgentBase(ABC):
    """智能体基类"""

    def __init__(self, spider):
        self.spider = spider

    @abstractmethod
    async def analyze(self, response):
        """分析页面并决策"""
        pass

    @abstractmethod
    async def extract(self, response):
        """提取数据"""
        pass


class SimpleAgent(AgentBase):
    """简单智能体实现"""

    async def analyze(self, response):
        """分析页面类型"""
        return {
            'type': self.detect_page_type(response),
            'needs_login': self.check_login(response),
            'is_dynamic': self.check_dynamic(response),
        }

    async def extract(self, response):
        """智能提取"""
        analysis = await self.analyze(response)

        if analysis['needs_login']:
            self.spider.logger.warning('需要登录')
            return []

        if analysis['type'] == 'list':
            return await self.extract_list(response)
        else:
            return await self.extract_detail(response)

    def detect_page_type(self, response):
        items = response.css('article, .item, .post')
        return 'list' if len(items) > 3 else 'detail'

    def check_login(self, response):
        return response.status in [401, 403]

    def check_dynamic(self, response):
        return 'react' in response.text.lower() or 'vue' in response.text.lower()

    async def extract_list(self, response):
        items = response.css('article, .item, .post')
        results = []
        for item in items:
            results.append({
                'title': item.css('h1, h2, h3::text').get(),
                'link': item.css('a::attr(href)').get(),
            })
        return results

    async def extract_detail(self, response):
        return [{
            'title': response.css('h1::text').get(),
            'content': ' '.join(response.css('p::text').getall()),
        }]


class AgentSpider(scrapy.Spider):
    """使用智能体的爬虫"""
    name = 'agent'

    def __init__(self, url=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not url:
            raise ValueError('需要 URL: scrapy crawl agent -a url=http://example.com')
        self.start_urls = [url]
        self.agent = SimpleAgent(self)

    async def parse(self, response):
        self.logger.info('智能体分析中...')
        results = await self.agent.extract(response)

        for item in results:
            yield item
