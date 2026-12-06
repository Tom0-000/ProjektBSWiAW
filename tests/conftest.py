import pytest

from posts.models import Comment, Post

PASSWORD = "Zielony-Rower-42"


@pytest.fixture
def alice(django_user_model):
    return django_user_model.objects.create_user(username="alice", password=PASSWORD)


@pytest.fixture
def bob(django_user_model):
    return django_user_model.objects.create_user(username="bob", password=PASSWORD)


@pytest.fixture
def alice_post(alice):
    return Post.objects.create(author=alice, title="Post Alicji", body="Treść")


@pytest.fixture
def alice_comment(alice, alice_post):
    return Comment.objects.create(author=alice, post=alice_post, body="Komentarz Alicji")
