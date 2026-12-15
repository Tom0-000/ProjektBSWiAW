from django.http import HttpResponse


class HealthCheckMiddleware:
    """Odpowiada na /healthz przed walidacją nagłówka Host.

    Load balancer sprawdza instancję pod jej prywatnym IP, które nie jest
    (i nie powinno być) w ALLOWED_HOSTS. Endpoint nie zwraca żadnych danych.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/healthz" and request.method == "GET":
            return HttpResponse("ok", content_type="text/plain")
        return self.get_response(request)
