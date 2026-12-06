"""
Widoki postów i komentarzy.

[W-06] Każda operacja zmieniająca dane przyjmuje wyłącznie POST (require_POST /
require_http_methods) i jest chroniona tokenem CSRF.
[W-07] Własność obiektu sprawdzana na serwerze w get_owned_or_403().
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import CommentForm, PostForm
from .models import Comment, Post


def get_owned_or_403(model, pk, user):
    """Zwraca obiekt tylko jeśli należy do użytkownika; w przeciwnym razie 403."""
    obj = get_object_or_404(model, pk=pk)
    if obj.author_id != user.id:
        raise PermissionDenied
    return obj


@require_GET
def post_list(request):
    posts = Post.objects.select_related("author")
    page = Paginator(posts, 20).get_page(request.GET.get("page"))
    return render(request, "posts/post_list.html", {"page": page})


@require_GET
def post_detail(request, pk):
    post = get_object_or_404(Post.objects.select_related("author"), pk=pk)
    comments = post.comments.select_related("author")
    return render(
        request,
        "posts/post_detail.html",
        {"post": post, "comments": comments, "comment_form": CommentForm()},
    )


@login_required
@require_http_methods(["GET", "POST"])
def post_create(request):
    form = PostForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user  # autor zawsze z sesji, nigdy z formularza
        post.save()
        messages.success(request, "Post dodany.")
        return redirect("post_detail", pk=post.pk)
    return render(request, "posts/post_form.html", {"form": form, "is_edit": False})


@login_required
@require_http_methods(["GET", "POST"])
def post_edit(request, pk):
    post = get_owned_or_403(Post, pk, request.user)
    form = PostForm(request.POST or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Post zaktualizowany.")
        return redirect("post_detail", pk=post.pk)
    return render(request, "posts/post_form.html", {"form": form, "is_edit": True})


@login_required
@require_POST
def post_delete(request, pk):
    post = get_owned_or_403(Post, pk, request.user)
    post.delete()
    messages.success(request, "Post usunięty.")
    return redirect("post_list")


@login_required
@require_POST
def comment_create(request, post_pk):
    post = get_object_or_404(Post, pk=post_pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        messages.success(request, "Komentarz dodany.")
        return redirect("post_detail", pk=post.pk)
    comments = post.comments.select_related("author")
    return render(
        request,
        "posts/post_detail.html",
        {"post": post, "comments": comments, "comment_form": form},
        status=400,
    )


@login_required
@require_http_methods(["GET", "POST"])
def comment_edit(request, pk):
    comment = get_owned_or_403(Comment, pk, request.user)
    form = CommentForm(request.POST or None, instance=comment)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Komentarz zaktualizowany.")
        return redirect("post_detail", pk=comment.post_id)
    return render(request, "posts/comment_form.html", {"form": form, "comment": comment})


@login_required
@require_POST
def comment_delete(request, pk):
    comment = get_owned_or_403(Comment, pk, request.user)
    post_id = comment.post_id
    comment.delete()
    messages.success(request, "Komentarz usunięty.")
    return redirect("post_detail", pk=post_id)
