"""Remembers the signed-in user for the length of a request so that generated
files (Word, PDF, Excel, HTML) can be styled with that user's current theme."""

from core.services.themes import reset_request_user, set_request_user


class ThemeContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = set_request_user(getattr(request, "user", None))
        try:
            return self.get_response(request)
        finally:
            reset_request_user(token)
