import asyncio
import json
from scrapy.exceptions import DropItem


class ValidationPipeline:
    async def process_item(self, item, spider):
        if not item.get('text'):
            raise DropItem(f'Missing text in {item}')
        if not item.get('author'):
            raise DropItem(f'Missing author in {item}')
        return item


class CleaningPipeline:
    async def process_item(self, item, spider):
        item['text'] = item['text'].strip()
        item['author'] = item['author'].strip()
        item['tags'] = [tag.strip() for tag in item.get('tags', [])]
        return item


class AsyncStoragePipeline:
    def __init__(self):
        self.items = []
        self.file = None

    async def open_spider(self, spider):
        self.file = open('quotes.jsonl', 'w', encoding='utf-8')
        spider.logger.info('Opened output file')

    async def close_spider(self, spider):
        if self.file:
            self.file.close()
        spider.logger.info(f'Saved {len(self.items)} items')

    async def process_item(self, item, spider):
        await asyncio.sleep(0.01)
        line = json.dumps(dict(item), ensure_ascii=False) + '\n'
        self.file.write(line)
        self.items.append(item)
        return item
