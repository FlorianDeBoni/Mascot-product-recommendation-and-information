from django.http import JsonResponse
from decouple import config

ENV_ALLOWED_ORIGINS = eval(config("CORS_ALLOWED_ORIGINS"))

ALLOWED_ORIGINS = []

for origin in ENV_ALLOWED_ORIGINS:
    ALLOWED_ORIGINS.append(origin)
    ALLOWED_ORIGINS.append(origin+"/")


class BlockUnauthorizedRequestsMiddleware:
    """Middleware to block unauthorized requests (Postman, cURL, direct access, etc.)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        origin = request.headers.get("Origin")
        referer = request.headers.get("Referer")
        # If no Origin or Referer (likely Postman/cURL), block request
        if not origin and not referer:
            return JsonResponse({"error": "Forbidden - Direct requests not allowed"}, status=403)

        # # If request is from an unauthorized origin, block it
        if origin and origin not in ALLOWED_ORIGINS and referer and referer not in ALLOWED_ORIGINS:
            return JsonResponse({"error": "Forbidden - Invalid origin"}, status=403)

        return self.get_response(request)
