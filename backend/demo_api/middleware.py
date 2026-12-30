import os

from django.http import HttpResponse
from django.utils.cache import patch_vary_headers


class DemoCorsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        configured_origins = os.getenv(
            'CORS_ALLOWED_ORIGINS',
            'http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001',
        )
        self.allowed_origins = {
            origin.strip().rstrip('/')
            for origin in configured_origins.split(',')
            if origin.strip()
        }

    def __call__(self, request):
        if request.method == 'OPTIONS':
            response = HttpResponse(status=204)
        else:
            response = self.get_response(request)

        origin = request.headers.get('Origin', '').rstrip('/')
        if origin and origin in self.allowed_origins:
            response['Access-Control-Allow-Origin'] = origin
            response['Access-Control-Allow-Methods'] = 'GET,POST,PATCH,PUT,OPTIONS'
            response['Access-Control-Allow-Headers'] = 'Content-Type,X-Demo-Admin'
            patch_vary_headers(response, ('Origin',))
        return response
