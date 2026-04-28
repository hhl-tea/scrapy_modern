import scrapy
from scrapy.http import FormRequest


class LoginSpider(scrapy.Spider):
    name = 'login'
    start_urls = ['http://quotes.toscrape.com/login']

    async def parse(self, response):
        if self.is_login_page(response):
            self.logger.info('Login required, submitting credentials')
            yield FormRequest.from_response(
                response,
                formdata={'username': 'admin', 'password': 'admin'},
                callback=self.after_login
            )
        else:
            yield from self.parse_content(response)

    async def after_login(self, response):
        if self.check_login_success(response):
            self.logger.info('Login successful')
            yield scrapy.Request('http://quotes.toscrape.com', callback=self.parse_content)
        else:
            self.logger.error('Login failed')

    def is_login_page(self, response):
        return response.css('form input[name="username"]') or \
               'login' in response.url.lower() or \
               response.status == 401

    def check_login_success(self, response):
        return 'logout' in response.text.lower() or \
               response.css('a[href*="logout"]')

    async def parse_content(self, response):
        for quote in response.css('div.quote'):
            yield {
                'text': quote.css('span.text::text').get(),
                'author': quote.css('small.author::text').get(),
            }
