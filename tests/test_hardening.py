"""Testy progów 3,5-4,5 po stronie aplikacji: W-17/18, W-29, W-30, R-03, R-04, R-11."""

import logging
import time

import pytest
from django.urls import reverse
from django_otp.oath import totp
from django_otp.plugins.otp_totp.models import TOTPDevice

from .conftest import PASSWORD

pytestmark = pytest.mark.django_db


@pytest.fixture
def seclog(caplog):
    """Logger 'security' ma propagate=False, więc podpinamy do niego handler caplog."""
    logger = logging.getLogger("security")
    logger.addHandler(caplog.handler)
    caplog.set_level(logging.INFO, logger="security")
    yield caplog
    logger.removeHandler(caplog.handler)


def current_token(device):
    return f"{totp(device.bin_key, step=device.step, t0=device.t0, digits=device.digits):06d}"


# --- W-17 / W-18: brak wycieków ---------------------------------------------------

def test_W17_404_has_no_stack_trace_and_git_hidden(client):
    for path in ["/.git/config", "/nie-ma-takiej-strony/", "/.env"]:
        response = client.get(path)
        assert response.status_code == 404
        body = response.content.decode()
        assert "Traceback" not in body and "DEBUG" not in body and "settings" not in body.lower()


def test_W17_debug_off():
    from django.conf import settings

    assert settings.DEBUG is False


def test_W17_403_page_is_friendly(client, bob, alice_post):
    client.force_login(bob)
    response = client.post(reverse("post_delete", args=[alice_post.pk]))
    assert response.status_code == 403
    assert "Traceback" not in response.content.decode()


def test_W18_no_secrets_in_url(client, alice):
    response = client.post(reverse("login"), {"username": "alice", "password": PASSWORD})
    assert response.status_code == 302
    assert PASSWORD not in response["Location"]
    assert "sessionid" not in response["Location"]


# --- W-29: brute force --------------------------------------------------------------

def test_W29_lockout_after_failed_attempts(client, alice):
    for _ in range(5):
        client.post(reverse("login"), {"username": "alice", "password": "zle-haslo"})
    # Nawet poprawne hasło jest teraz odrzucone.
    response = client.post(reverse("login"), {"username": "alice", "password": PASSWORD})
    assert response.status_code == 429
    assert "_auth_user_id" not in client.session


def test_W29_other_user_not_locked(client, alice, bob):
    for _ in range(5):
        client.post(reverse("login"), {"username": "alice", "password": "zle-haslo"})
    response = client.post(reverse("login"), {"username": "bob", "password": PASSWORD})
    assert response.status_code == 302


# --- W-30: logi bezpieczeństwa i prawdziwe IP ---------------------------------------

def test_W30_login_events_logged_with_ip_and_no_password(client, alice, seclog):
    client.post(reverse("login"), {"username": "alice", "password": "zle-haslo"})
    client.post(reverse("login"), {"username": "alice", "password": PASSWORD})
    text = seclog.text
    assert "login_failed user=alice ip=" in text
    assert "login_success user=alice ip=" in text
    assert "zle-haslo" not in text and PASSWORD not in text


def test_W30_access_denied_logged(client, bob, alice_post, seclog):
    client.force_login(bob)
    client.post(reverse("post_delete", args=[alice_post.pk]))
    assert "access_denied status=403 user=bob" in seclog.text


def test_W30_real_ip_from_trusted_proxy(client, alice, seclog, settings):
    settings.TRUSTED_PROXY_COUNT = 1
    # Klient podszywa się pod 6.6.6.6, a zaufane proxy dopisało jego prawdziwy adres.
    client.post(
        reverse("login"),
        {"username": "alice", "password": "zle-haslo"},
        HTTP_X_FORWARDED_FOR="6.6.6.6, 203.0.113.7",
    )
    assert "login_failed user=alice ip=203.0.113.7" in seclog.text
    assert "6.6.6.6" not in seclog.text


def test_W30_xff_ignored_without_trusted_proxy(client, alice, seclog, settings):
    settings.TRUSTED_PROXY_COUNT = 0
    client.post(
        reverse("login"),
        {"username": "alice", "password": "zle-haslo"},
        HTTP_X_FORWARDED_FOR="6.6.6.6",
    )
    assert "ip=127.0.0.1" in seclog.text and "6.6.6.6" not in seclog.text


def test_W30_log_forging_prevented(client, seclog):
    client.post(reverse("login"), {"username": "x\nSECURITY login_success user=admin", "password": "a"})
    assert "\nSECURITY login_success user=admin" not in seclog.text


def test_W30_path_in_access_denied_log_is_sanitized(rf, seclog):
    from django.contrib.auth.models import AnonymousUser
    from django.http import HttpResponse

    from accounts.middleware import SecurityEventsMiddleware

    request = rf.get("/x")
    request.path = "/a\nSECURITY login_success user=admin"  # nowa linia w ścieżce, np. z %0A
    request.user = AnonymousUser()
    SecurityEventsMiddleware(lambda r: HttpResponse(status=403))(request)
    assert "access_denied status=403" in seclog.text
    assert "\nSECURITY login_success user=admin" not in seclog.text


# --- R-04: CSP ------------------------------------------------------------------------

def test_R04_csp_without_unsafe_inline(client):
    header = client.get(reverse("post_list"))["Content-Security-Policy"]
    assert "unsafe-inline" not in header and "unsafe-eval" not in header
    assert "script-src 'self'" in header and "frame-ancestors 'none'" in header


def test_R04_templates_have_no_inline_code(client, alice):
    import pathlib
    import re

    for path in pathlib.Path("templates").rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"<script(?![^>]*\bsrc=)", text), path
        assert not re.search(r"<style|\sstyle=|\son[a-z]+=", text), path


# --- R-03: MFA TOTP ---------------------------------------------------------------------

def enable_mfa(client, user):
    client.force_login(user)
    assert client.get(reverse("mfa_setup")).status_code == 200
    device = TOTPDevice.objects.get(user=user, confirmed=False)
    response = client.post(
        reverse("mfa_setup"), {"token": current_token(device), "current_password": PASSWORD}
    )
    assert response.status_code == 302
    device.refresh_from_db()
    assert device.confirmed
    client.post(reverse("logout"))
    # django-otp odrzuca ponowne użycie kodu z tego samego okna czasowego (anty-replay);
    # w teście resetujemy licznik, żeby użyć kodu jeszcze raz.
    device.last_t = -1
    device.save(update_fields=["last_t"])
    return device


def test_R03_otp_code_cannot_be_replayed(client, alice):
    device = enable_mfa(client, alice)
    data = {"username": "alice", "password": PASSWORD, "otp_token": current_token(device)}
    assert client.post(reverse("login"), data).status_code == 302
    client.post(reverse("logout"))
    assert client.post(reverse("login"), data).status_code == 200  # ten sam kod odrzucony


def test_R03_login_requires_otp_when_enabled(client, alice, settings):
    settings.OTP_TOTP_THROTTLE_FACTOR = 0  # produkcyjnie: opóźnienie po błędnym kodzie
    device = enable_mfa(client, alice)
    # samo hasło nie wystarcza
    r = client.post(reverse("login"), {"username": "alice", "password": PASSWORD})
    assert r.status_code == 200 and "_auth_user_id" not in client.session
    # zły kod
    r = client.post(
        reverse("login"), {"username": "alice", "password": PASSWORD, "otp_token": "000000"}
    )
    assert r.status_code == 200 and "_auth_user_id" not in client.session
    # dobry kod
    r = client.post(
        reverse("login"),
        {"username": "alice", "password": PASSWORD, "otp_token": current_token(device)},
    )
    assert r.status_code == 302 and "_auth_user_id" in client.session


def test_R03_wrong_otp_counts_towards_lockout(client, alice):
    enable_mfa(client, alice)
    for _ in range(5):
        client.post(
            reverse("login"), {"username": "alice", "password": PASSWORD, "otp_token": "000000"}
        )
    r = client.post(reverse("login"), {"username": "alice", "password": PASSWORD})
    assert r.status_code == 429


def test_R03_setup_requires_password(client, alice):
    client.force_login(alice)
    client.get(reverse("mfa_setup"))
    device = TOTPDevice.objects.get(user=alice, confirmed=False)
    client.post(reverse("mfa_setup"), {"token": current_token(device), "current_password": "zle"})
    device.refresh_from_db()
    assert not device.confirmed


def test_R03_disable_requires_password(client, alice):
    enable_mfa(client, alice)
    device = TOTPDevice.objects.get(user=alice)
    client.post(
        reverse("login"),
        {"username": "alice", "password": PASSWORD, "otp_token": current_token(device)},
    )
    client.post(reverse("mfa_disable"), {"current_password": "zle"})
    assert TOTPDevice.objects.filter(user=alice).exists()
    client.post(reverse("mfa_disable"), {"current_password": PASSWORD})
    assert not TOTPDevice.objects.filter(user=alice).exists()


# --- R-11: timeout sesji i ponowne hasło ----------------------------------------------------

def test_R11_idle_timeout_configured(settings):
    assert settings.SESSION_COOKIE_AGE <= 60 * 30
    assert settings.SESSION_SAVE_EVERY_REQUEST is True


def test_R11_absolute_timeout_logs_out(client, alice):
    client.force_login(alice)
    client.get(reverse("post_create"))  # ustawia session_started
    session = client.session
    session["session_started"] = int(time.time()) - 60 * 60 * 9
    session.save()
    response = client.get(reverse("post_create"))
    assert response.status_code == 302 and reverse("login") in response["Location"]


def test_R11_email_change_requires_password(client, alice):
    client.force_login(alice)
    client.post(reverse("account"), {"email": "evil@example.com", "current_password": "zle"})
    alice.refresh_from_db()
    assert alice.email == ""
    client.post(reverse("account"), {"email": "ok@example.com", "current_password": PASSWORD})
    alice.refresh_from_db()
    assert alice.email == "ok@example.com"


def test_R11_account_requires_login(client):
    r = client.get(reverse("account"))
    assert r.status_code == 302 and reverse("login") in r["Location"]
