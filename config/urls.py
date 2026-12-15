from django.http import HttpResponse
from django.urls import include, path
from django.views.decorators.http import require_GET


@require_GET
def healthz(request):
    """Zapasowy endpoint /healthz. Zwykłe GET obsługuje już HealthCheckMiddleware (config/middleware.py), który stoi pierwszy w MIDDLEWARE."""
    return HttpResponse("ok", content_type="text/plain")


urlpatterns = [
    path("", include("posts.urls")),
    path("accounts/", include("accounts.urls")),
    path("healthz", healthz, name="healthz"),
]
