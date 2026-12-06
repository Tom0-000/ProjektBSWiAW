"""Testy bezpieczeństwa uwierzytelniania i sesji: W-02, W-03, W-04, W-05, W-14."""

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse

from .conftest import PASSWORD

pytestmark = pytest.mark.django_db


def test_W02_password_stored_as_argon2id(client):
    client.post(
        reverse("register"),
        {"username": "carol", "password1": PASSWORD, "password2": PASSWORD},
    )
    user = get_user_model().objects.get(username="carol")
    assert user.password.startswith("argon2$argon2id$")
    assert PASSWORD not in user.password


def test_W03_audit_detects_default_account(django_user_model):
    django_user_model.objects.create_user(username="admin", password="admin")
    with pytest.raises(CommandError):
        call_command("audit_default_accounts")


def test_W03_audit_passes_for_strong_passwords(alice, bob):
    call_command("audit_default_accounts")  # nie rzuca wyjątku


def test_W04_session_cookie_flags(client, alice):
    response = client.post(reverse("login"), {"username": "alice", "password": PASSWORD})
    cookie = response.cookies[settings.SESSION_COOKIE_NAME]
    assert cookie["secure"]
    assert cookie["httponly"]
    assert cookie["samesite"] == "Lax"


def test_W05_new_session_id_after_login(client, alice):
    old_key = client.session.session_key  # sesja anonimowa przed logowaniem
    client.post(reverse("login"), {"username": "alice", "password": PASSWORD})
    new_key = client.cookies[settings.SESSION_COOKIE_NAME].value
    assert new_key != old_key
    assert not Session.objects.filter(session_key=old_key).exists()


def test_W05_logout_invalidates_session_on_server(client, alice):
    client.post(reverse("login"), {"username": "alice", "password": PASSWORD})
    key = client.cookies[settings.SESSION_COOKIE_NAME].value
    assert Session.objects.filter(session_key=key).exists()

    client.post(reverse("logout"))

    assert not Session.objects.filter(session_key=key).exists()
    # Stare ciasteczko podane ręcznie nie daje już dostępu:
    client.cookies[settings.SESSION_COOKIE_NAME] = key
    response = client.get(reverse("post_create"))
    assert response.status_code == 302 and reverse("login") in response["Location"]


def test_W06_logout_via_get_not_allowed(client, alice):
    client.force_login(alice)
    assert client.get(reverse("logout")).status_code == 405


def test_W14_common_password_rejected(client):
    client.post(
        reverse("register"),
        {"username": "dave", "password1": "password123", "password2": "password123"},
    )
    assert not get_user_model().objects.filter(username="dave").exists()


def test_W14_short_password_rejected(client):
    client.post(
        reverse("register"),
        {"username": "erin", "password1": "Ab1-xyz", "password2": "Ab1-xyz"},
    )
    assert not get_user_model().objects.filter(username="erin").exists()


def test_W15_password_change_requires_old_password(client, alice):
    client.force_login(alice)
    client.post(
        reverse("password_change"),
        {
            "old_password": "zle-haslo",
            "new_password1": "Nowe-Haslo-Bardzo-Dlugie",
            "new_password2": "Nowe-Haslo-Bardzo-Dlugie",
        },
    )
    alice.refresh_from_db()
    assert alice.check_password(PASSWORD)
