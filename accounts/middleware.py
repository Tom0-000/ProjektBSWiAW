# Middleware: prawdziwe IP klienta (W-30), timeout bezwzględny sesji (R-11), log odmów (W-30).

import logging
import time

from django.conf import settings
from django.contrib.auth import logout

security_log = logging.getLogger("security")


def safe_for_log(value) -> str:
    # Zamienia znaki nowej linii na spacje i skraca tekst, żeby nie dało się wstrzyknąć fałszywego wpisu do logu
    return str(value).replace("\n", " ").replace("\r", " ")[:150]


def client_ip(request) -> str:
    return safe_for_log(request.META.get("REMOTE_ADDR", "-"))


class RealClientIPMiddleware:

    # Ustawia REMOTE_ADDR na adres klienta z X-Forwarded-For, ale TYLKO gdy przed aplikacją stoi znana liczba zaufanych proxy (TRUSTED_PROXY_COUNT).
    # Każde proxy dopisuje na końcu adres, od którego dostało połączenie, więc wiarygodny jest wpis N-ty od PRAWEJ. Wpisy z lewej klient mógł sfałszować i ignorujemy je.


    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        n = settings.TRUSTED_PROXY_COUNT
        xff = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if n > 0 and xff:
            parts = [p.strip() for p in xff.split(",") if p.strip()]
            if len(parts) >= n:
                request.META["REMOTE_ADDR"] = parts[-n]
        return self.get_response(request)


class SecurityEventsMiddleware:
    # Bezwzględny timeout sesji [R-11] i logowanie odmów dostępu (401/403) [W-30]

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            started = request.session.setdefault("session_started", int(time.time()))
            if time.time() - started > settings.SESSION_ABSOLUTE_TIMEOUT:
                security_log.info(
                    "session_expired user=%s ip=%s",
                    safe_for_log(request.user.get_username()),
                    client_ip(request),
                )
                logout(request)
        response = self.get_response(request)
        if response.status_code in (401, 403, 429):
            user = safe_for_log(request.user.get_username()) if request.user.is_authenticated else "anonymous"
            security_log.warning(
                "access_denied status=%s user=%s ip=%s method=%s path=%s",
                response.status_code,
                user,
                client_ip(request),
                safe_for_log(request.method),
                safe_for_log(request.path),
            )
        return response
