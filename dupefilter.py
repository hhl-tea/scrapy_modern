import logging
from typing import Optional, Set

from scrapy import Request
from scrapy.dupefilters import RFPDupeFilter
from scrapy.utils.request import request_fingerprint


class CustomDupeFilter(RFPDupeFilter):
    def __init__(self, path: Optional[str] = None, debug: bool = False):
        super().__init__(path, debug)
        self.duplicate_count: int = 0
        self._logger: logging.Logger = logging.getLogger(self.__class__.__name__)

    def request_seen(self, request: Request) -> bool:
        fp = self.request_fingerprint(request)
        if fp in self.fingerprints:
            self.duplicate_count += 1
            spider = request.meta.get('spider')
            logger = spider.logger if spider else self._logger
            logger.info(
                f'Duplicate request filtered: {request.url} (total: {self.duplicate_count})'
            )
            return True
        self.fingerprints.add(fp)
        return False

    def log(self, request: Request, spider) -> None:
        spider.logger.debug(f'Filtered duplicate: {request.url}')
