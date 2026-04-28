from scrapy.dupefilters import RFPDupeFilter
from scrapy.utils.request import request_fingerprint


class CustomDupeFilter(RFPDupeFilter):
    def __init__(self, path=None, debug=False):
        super().__init__(path, debug)
        self.duplicate_count = 0

    def request_seen(self, request):
        fp = self.request_fingerprint(request)
        if fp in self.fingerprints:
            self.duplicate_count += 1
            request.meta.get('spider').logger.info(
                f'Duplicate request filtered: {request.url} (total: {self.duplicate_count})'
            )
            return True
        self.fingerprints.add(fp)
        return False

    def log(self, request, spider):
        spider.logger.debug(f'Filtered duplicate: {request.url}')
