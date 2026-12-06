from django.contrib.auth import get_user_model, login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods


class RegisterForm(UserCreationForm):
    """Rejestracja: walidatory haseł z AUTH_PASSWORD_VALIDATORS (W-14), hash Argon2id (W-02)."""

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username",)


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("post_list")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)  # [W-05] login() tworzy nowy identyfikator sesji
        return redirect("post_list")
    return render(request, "registration/register.html", {"form": form})
