from django.db import connection
from django.conf import settings
from typing import Callable
from django.http import HttpRequest, HttpResponse


class QueryCountMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        start_queries = len(connection.queries)
        
        response = self.get_response(request)
        
        if settings.DEBUG:
            total_queries = len(connection.queries) - start_queries
            response['X-Query-Count'] = str(total_queries)
            
        return response
