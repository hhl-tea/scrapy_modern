from typing import Tuple

from scrapy import Request, Spider
from scrapy.http import Response


class LoginCheckMiddleware:
    """Detect login-required responses by status code, URL patterns, and form markers."""

    def __init__(self) -> None:
        self.login_indicators: Tuple[str, ...] = (
            'login', 'signin', 'auth', 'unauthorized',
        )

    async def process_response(self, request: Request, response: Response, spider: Spider) -> Response:
        if self.needs_login(response):
            spider.logger.warning(f'Login required for: {request.url}')
            response.meta['login_required'] = True
        return response

    def needs_login(self, response: Response) -> bool:
        if response.status in (401, 403):
            return True

        url_lower = response.url.lower()
        if any(indicator in url_lower for indicator in self.login_indicators):
            return True

        if response.css('form input[name="username"]') or \
           response.css('form input[name="password"]'):
            return True

        return False
