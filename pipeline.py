import json
import os
import time
from collections import defaultdict
from typing import Any, Dict, List, Optional

from scrapy import Spider
from scrapy.exceptions import DropItem

import config


class ValidationPipeline:
    """Validate that items have required fields before processing."""

    async def process_item(self, item: Dict[str, Any], spider: Spider) -> Dict[str, Any]:
        if not item.get('text'):
            raise DropItem(f'Missing text in {item}')
        if not item.get('author'):
            raise DropItem(f'Missing author in {item}')
        return item


class CleaningPipeline:
    """Strip whitespace from string fields."""

    async def process_item(self, item: Dict[str, Any], spider: Spider) -> Dict[str, Any]:
        item['text'] = item['text'].strip()
        item['author'] = item['author'].strip()
        item['tags'] = [tag.strip() for tag in item.get('tags', [])]
        return item


class AsyncStoragePipeline:
    """Async-aware pipeline that writes items to a JSONL file with flush."""

    def __init__(self) -> None:
        self.items: List[Dict[str, Any]] = []
        self.file: Optional[Any] = None
        self.output_file: str = 'quotes.jsonl'

    async def open_spider(self, spider: Spider) -> None:
        # Allow per-spider override, otherwise use config.py
        self.output_file = spider.settings.get('OUTPUT_FILE') or config.OUTPUT_FILE
        output_dir = config.OUTPUT_DIR
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            self.output_file = os.path.join(output_dir, self.output_file)

        self.file = open(self.output_file, 'w', encoding='utf-8', buffering=1)
        spider.logger.info(f'Opened output file: {self.output_file} (line-buffered)')

    async def close_spider(self, spider: Spider) -> None:
        if self.file:
            self.file.flush()
            self.file.close()
        spider.logger.info(f'Saved {len(self.items)} items')

    async def process_item(self, item: Dict[str, Any], spider: Spider) -> Dict[str, Any]:
        line = json.dumps(dict(item), ensure_ascii=False) + '\n'
        self.file.write(line)
        self.items.append(item)
        return item


class CrossValidationPipeline:
    """Cross-validate items from multiple sources on matching keys.

    Buffers items by key to compare fields across sources, then evicts
    entries older than CACHE_TTL seconds to prevent memory leaks.
    """

    CACHE_TTL: float = 300.0  # 5 minutes

    def __init__(self) -> None:
        self.source_buffer: Dict[str, Dict[str, Any]] = {}
        self._timestamps: Dict[str, float] = {}

    async def process_item(self, item: Dict[str, Any], spider: Spider) -> Dict[str, Any]:
        source = item.get('_source', 'unknown')
        key = item.get('_key')

        if not key:
            return item

        self._evict_stale()

        if key not in self.source_buffer:
            self.source_buffer[key] = {}
            self._timestamps[key] = time.time()

        self.source_buffer[key][source] = item

        if len(self.source_buffer[key]) >= 2:
            sources = list(self.source_buffer[key].values())
            if self._validate_consistency(sources):
                spider.logger.debug(f'Cross-validation passed for {key}')
            else:
                spider.logger.warning(f'Data discrepancy detected for {key}: {sources}')
            # Clean up after validation
            del self.source_buffer[key]
            del self._timestamps[key]

        return item

    def _evict_stale(self) -> None:
        """Remove entries that have exceeded the TTL to prevent memory leaks."""
        now = time.time()
        stale_keys = [k for k, t in self._timestamps.items() if now - t > self.CACHE_TTL]
        for k in stale_keys:
            del self.source_buffer[k]
            del self._timestamps[k]

    def _validate_consistency(self, items: List[Dict[str, Any]]) -> bool:
        critical_fields = ['price', 'stock', 'title']
        for field in critical_fields:
            values = [item.get(field) for item in items if item.get(field) is not None]
            if len({str(v) for v in values}) > 1:
                return False
        return True
