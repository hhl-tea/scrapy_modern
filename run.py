import sys
import asyncio
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from spider import ModernSpider


def main():
    settings = get_project_settings()

    process = CrawlerProcess(settings)
    process.crawl(ModernSpider)

    try:
        process.start()
    except KeyboardInterrupt:
        print('\nStopped by user')
        sys.exit(0)
    except Exception as e:
        print(f'Error: {e}')
        sys.exit(1)


if __name__ == '__main__':
    main()
