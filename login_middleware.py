class LoginCheckMiddleware:
    def __init__(self):
        self.login_indicators = [
            'login', 'signin', 'auth', 'unauthorized'
        ]

    async def process_response(self, request, response, spider):
        if self.needs_login(response):
            spider.logger.warning(f'Login required for: {request.url}')
            response.meta['login_required'] = True

        return response

    def needs_login(self, response):
        if response.status == 401 or response.status == 403:
            return True

        url_lower = response.url.lower()
        if any(indicator in url_lower for indicator in self.login_indicators):
            return True

        if response.css('form input[name="username"]') or \
           response.css('form input[name="password"]'):
            return True

        return False
