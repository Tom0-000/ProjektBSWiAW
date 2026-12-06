"""[W-10] Walidacja po stronie serwera: wymagane pola, limity długości, brak samych spacji."""

from django import forms

from .models import Comment, Post


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "body"]
        labels = {"title": "Tytuł", "body": "Treść"}
        widgets = {"body": forms.Textarea(attrs={"rows": 8})}


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        labels = {"body": "Komentarz"}
        widgets = {"body": forms.Textarea(attrs={"rows": 3})}
