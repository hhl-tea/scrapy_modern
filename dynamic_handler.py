from scrapy_playwright.handler import ScrapyPlaywrightDownloadHandler


class DynamicDownloadHandler:
    """处理动态网页的下载器"""

    @classmethod
    def from_crawler(cls, crawler):
        return cls()

    async def download_request(self, request, spider):
        pass
