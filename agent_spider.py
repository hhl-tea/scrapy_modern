from typing import Any, Dict, Generator, List, Optional

from scrapy import Spider
from scrapy.http import Response


class AgentBase:
    """Agent base class for analyzing and extracting from responses."""

    def __init__(self, spider: Spider) -> None:
        self.spider = spider

    async def analyze(self, response: Response) -> Dict[str, Any]:
        """Analyze page and make decisions."""
        raise NotImplementedError

    async def extract(self, response: Response) -> List[Dict[str, Any]]:
        """Extract data from the response."""
        raise NotImplementedError


class SimpleAgent(AgentBase):
    """Simple agent that detects page type and extracts intelligently."""

    async def analyze(self, response: Response) -> Dict[str, Any]:
        return {
            'type': self.detect_page_type(response),
            'needs_login': self.check_login(response),
            'is_dynamic': self.check_dynamic(response),
        }

    async def extract(self, response: Response) -> List[Dict[str, Any]]:
        analysis = await self.analyze(response)

        if analysis['needs_login']:
            self.spider.logger.warning('需要登录')
            return []

        if analysis['type'] == 'list':
            return await self.extract_list(response)
        else:
            return await self.extract_detail(response)

    @staticmethod
    def detect_page_type(response: Response) -> str:
        items = response.css('article, .item, .post')
        return 'list' if len(items) > 3 else 'detail'

    @staticmethod
    def check_login(response: Response) -> bool:
        return response.status in (401, 403)

    @staticmethod
    def check_dynamic(response: Response) -> bool:
        text = response.text.lower()
        return 'react' in text or 'vue' in text

    @staticmethod
    async def extract_list(response: Response) -> List[Dict[str, Optional[str]]]:
        items = response.css('article, .item, .post')
        results = []
        for item in items:
            results.append({
                'title': item.css('h1, h2, h3::text').get(),
                'link': item.css('a::attr(href)').get(),
            })
        return results

    @staticmethod
    async def extract_detail(response: Response) -> List[Dict[str, Optional[str]]]:
        return [{
            'title': response.css('h1::text').get(),
            'content': ' '.join(response.css('p::text').getall()),
        }]


class AgentSpider(Spider):
    """Spider that uses a SimpleAgent for intelligent extraction."""
    name = 'agent'

    def __init__(self, url: Optional[str] = None, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        if not url:
            raise ValueError('需要 URL: scrapy crawl agent -a url=http://example.com')
        self.start_urls = [url]
        self.agent = SimpleAgent(self)

    async def parse(self, response: Response) -> Generator[Dict[str, Any], None, None]:
        self.logger.info('智能体分析中...')
        results = await self.agent.extract(response)
        for item in results:
            yield item
