"""Testy funkcji i bezpieczeństwa postów/komentarzy: W-01, W-06, W-07, W-08, W-09, W-10."""

import pytest
from django.test import Client
from django.urls import reverse

from posts.models import Comment, Post

pytestmark = pytest.mark.django_db


# --- W-01: podstawowe CRUD -----------------------------------------------------

def test_W01_create_edit_delete_post(client, alice):
    client.force_login(alice)
    client.post(reverse("post_create"), {"title": "Tytuł", "body": "Treść"})
    post = Post.objects.get(title="Tytuł")
    assert post.author == alice

    client.post(reverse("post_edit", args=[post.pk]), {"title": "Nowy", "body": "Treść"})
    post.refresh_from_db()
    assert post.title == "Nowy"

    client.post(reverse("post_delete", args=[post.pk]))
    assert not Post.objects.filter(pk=post.pk).exists()


def test_W01_create_edit_delete_comment(client, alice, alice_post):
    client.force_login(alice)
    client.post(reverse("comment_create", args=[alice_post.pk]), {"body": "Hej"})
    comment = Comment.objects.get(body="Hej")

    client.post(reverse("comment_edit", args=[comment.pk]), {"body": "Hej2"})
    comment.refresh_from_db()
    assert comment.body == "Hej2"

    client.post(reverse("comment_delete", args=[comment.pk]))
    assert not Comment.objects.filter(pk=comment.pk).exists()


def test_anonymous_cannot_create_post(client):
    response = client.post(reverse("post_create"), {"title": "x", "body": "y"})
    assert response.status_code == 302
    assert Post.objects.count() == 0


# --- W-06: CSRF i brak zmian przez GET ------------------------------------------

def test_W06_post_without_csrf_token_rejected(alice):
    csrf_client = Client(enforce_csrf_checks=True)
    csrf_client.force_login(alice)
    response = csrf_client.post(reverse("post_create"), {"title": "x", "body": "y"})
    assert response.status_code == 403
    assert Post.objects.count() == 0


@pytest.mark.parametrize("name", ["post_delete", "comment_delete"])
def test_W06_delete_via_get_not_allowed(client, alice, alice_post, alice_comment, name):
    client.force_login(alice)
    pk = alice_post.pk if name == "post_delete" else alice_comment.pk
    assert client.get(reverse(name, args=[pk])).status_code == 405
    assert Post.objects.filter(pk=alice_post.pk).exists()
    assert Comment.objects.filter(pk=alice_comment.pk).exists()


# --- W-07: autoryzacja na serwerze ----------------------------------------------

def test_W07_other_user_cannot_edit_post(client, bob, alice_post):
    client.force_login(bob)
    assert client.get(reverse("post_edit", args=[alice_post.pk])).status_code == 403
    response = client.post(
        reverse("post_edit", args=[alice_post.pk]), {"title": "HACK", "body": "HACK"}
    )
    assert response.status_code == 403
    alice_post.refresh_from_db()
    assert alice_post.title == "Post Alicji"


def test_W07_other_user_cannot_delete_post(client, bob, alice_post):
    client.force_login(bob)
    assert client.post(reverse("post_delete", args=[alice_post.pk])).status_code == 403
    assert Post.objects.filter(pk=alice_post.pk).exists()


def test_W07_other_user_cannot_edit_or_delete_comment(client, bob, alice_comment):
    client.force_login(bob)
    r1 = client.post(reverse("comment_edit", args=[alice_comment.pk]), {"body": "HACK"})
    r2 = client.post(reverse("comment_delete", args=[alice_comment.pk]))
    assert r1.status_code == 403 and r2.status_code == 403
    alice_comment.refresh_from_db()
    assert alice_comment.body == "Komentarz Alicji"


def test_W07_author_cannot_be_spoofed(client, alice, bob):
    client.force_login(bob)
    client.post(reverse("post_create"), {"title": "t", "body": "b", "author": alice.pk})
    assert Post.objects.get(title="t").author == bob


# --- W-08: XSS -----------------------------------------------------------------

def test_W08_user_content_is_escaped(client, alice):
    payload = '<script>alert("xss")</script>'
    post = Post.objects.create(author=alice, title=payload, body=payload)
    html = client.get(reverse("post_detail", args=[post.pk])).content.decode()
    assert "<script>alert" not in html
    assert "&lt;script&gt;" in html


# --- W-09: SQL injection ----------------------------------------------------------

def test_W09_sql_payload_stored_literally(client, alice):
    client.force_login(alice)
    payload = "'; DROP TABLE posts_post; --"
    client.post(reverse("post_create"), {"title": payload, "body": payload})
    assert Post.objects.get().title == payload  # tabela istnieje, tekst zapisany dosłownie


# --- W-10: walidacja ------------------------------------------------------------

@pytest.mark.parametrize(
    "data",
    [
        {"title": "", "body": "ok"},
        {"title": "   ", "body": "ok"},
        {"title": "ok", "body": ""},
        {"title": "x" * 201, "body": "ok"},
        {"title": "ok", "body": "x" * 5001},
    ],
)
def test_W10_invalid_post_rejected(client, alice, data):
    client.force_login(alice)
    response = client.post(reverse("post_create"), data)
    assert response.status_code == 200  # formularz z błędami
    assert Post.objects.count() == 0


def test_W10_too_long_comment_rejected(client, alice, alice_post):
    client.force_login(alice)
    response = client.post(reverse("comment_create", args=[alice_post.pk]), {"body": "x" * 2001})
    assert response.status_code == 400
    assert Comment.objects.count() == 0


def test_healthz(client):
    assert client.get("/healthz").content == b"ok"


def test_healthz_works_for_alb_with_private_ip_host(client):
    """Health check ALB przychodzi z prywatnym IP w nagłówku Host (W-22)."""
    response = client.get("/healthz", HTTP_HOST="10.0.1.25")
    assert response.status_code == 200


def test_unknown_host_rejected_for_normal_pages(client):
    response = client.get("/", HTTP_HOST="evil.example.com")
    assert response.status_code == 400
