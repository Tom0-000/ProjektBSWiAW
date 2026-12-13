"""[W-30] Zdarzenia uwierzytelniania trafiają do loggera "security"."""

import logging

from axes.signals import user_locked_out
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver

from .middleware import client_ip

log = logging.getLogger("security")


def _safe(value) -> str:
    # Chroni przed wstrzykiwaniem nowych linii do logu (log forging).
    return str(value).replace("\n", " ").replace("\r", " ")[:150]


@receiver(user_logged_in)
def on_login(sender, request, user, **kwargs):
    if request is not None:
        log.info("login_success user=%s ip=%s", _safe(user.get_username()), client_ip(request))


@receiver(user_logged_out)
def on_logout(sender, request, user, **kwargs):
    if request is not None and user is not None:
        log.info("logout user=%s ip=%s", _safe(user.get_username()), client_ip(request))


@receiver(user_login_failed)
def on_login_failed(sender, credentials, request=None, **kwargs):
    ip = client_ip(request) if request is not None else "-"
    log.warning("login_failed user=%s ip=%s", _safe(credentials.get("username", "")), ip)


@receiver(user_locked_out)
def on_locked_out(sender, request=None, username=None, ip_address=None, **kwargs):
    log.warning("account_locked user=%s ip=%s", _safe(username), _safe(ip_address))
