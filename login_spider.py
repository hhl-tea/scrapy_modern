import os
from typing import Any, Dict, Generator, Optional

from scrapy import Request, Spider
from scrapy.http import FormRequest, Response

import config


class LoginSpider(Spider):
    """Spider that handles form-based login before crawling content.

    Credentials are read from config.py, which falls back to environment variables.
    """

    name = 'login'

    def __init__(self, url: Optional[str] = None, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.start_urls = [url or config.LOGIN_START_URL]
        self._username = config.LOGIN_USERNAME
        self._password = config.LOGIN_PASSWORD

    async def parse(self, response: Response) -> Generator[Any, None, None]:
        if self.is_login_page(response):
            self.logger.info('Login required, submitting credentials')
            yield FormRequest.from_response(
                response,
                formdata={'username': self._username, 'password': self._password},
                callback=self.after_login,
            )
        else:
            async for item in self.parse_content(response):
                yield item

    async def after_login(self, response: Response) -> Generator[Request, None, None]:
        if self.check_login_success(response):
            self.logger.info('Login successful')
            yield Request(config.DEFAULT_START_URL, callback=self.parse_content)
        else:
            self.logger.error('Login failed')

    @staticmethod
    def is_login_page(response: Response) -> bool:
        return bool(response.css('form input[name="username"]')) or \
               'login' in response.url.lower() or \
               response.status == 401

    @staticmethod
    def check_login_success(response: Response) -> bool:
        return 'logout' in response.text.lower() or \
               bool(response.css('a[href*="logout"]'))

    @staticmethod
    async def parse_content(response: Response) -> Generator[Dict[str, Any], None, None]:
        for quote in response.css('div.quote'):
            yield {
                'text': quote.css('span.text::text').get(),
                'author': quote.css('small.author::text').get(),
            }
