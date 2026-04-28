import scrapy
import json


class AjaxSpider(scrapy.Spider):
    name = 'ajax'

    def start_requests(self):
        api_url = 'https://quotes.toscrape.com/api/quotes?page=1'
        yield scrapy.Request(api_url, callback=self.parse_api)

    async def parse_api(self, response):
        data = json.loads(response.text)

        for quote in data.get('quotes', []):
            yield {
                'text': quote.get('text'),
                'author': quote.get('author', {}).get('name'),
                'tags': quote.get('tags', []),
            }

        if data.get('has_next'):
            next_page = data.get('page') + 1
            yield scrapy.Request(
                f'https://quotes.toscrape.com/api/quotes?page={next_page}',
                callback=self.parse_api
            )
