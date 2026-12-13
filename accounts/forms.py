from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.signals import user_login_failed
from django_otp import devices_for_user
from django_otp.plugins.otp_totp.models import TOTPDevice


class RegisterForm(UserCreationForm):
    """Rejestracja: walidatory haseł z AUTH_PASSWORD_VALIDATORS (W-14), hash Argon2id (W-02)."""

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username",)


class LoginForm(AuthenticationForm):
    """
    Logowanie z opcjonalnym kodem TOTP [R-03]. Pole kodu jest wymagane, jeśli konto
    ma potwierdzone urządzenie TOTP. Błędny kod liczy się jako nieudane logowanie
    (django-axes, W-29) i trafia do logu bezpieczeństwa (W-30).
    """

    otp_token = forms.CharField(
        label="Kod z aplikacji uwierzytelniającej (tylko jeśli włączone MFA)",
        required=False,
        max_length=8,
        widget=forms.TextInput(attrs={"autocomplete": "one-time-code", "inputmode": "numeric"}),
    )

    def clean(self):
        cleaned = super().clean()  # sprawdza login + hasło, rzuca błąd przy złym haśle
        user = self.get_user()
        if user is None:
            return cleaned
        devices = list(devices_for_user(user, confirmed=True))
        if devices:
            token = (cleaned.get("otp_token") or "").strip()
            if not token or not any(d.verify_token(token) for d in devices):
                user_login_failed.send(
                    sender=__name__,
                    credentials={"username": user.get_username()},
                    request=self.request,
                )
                self.user_cache = None
                raise forms.ValidationError(
                    "Podaj poprawny kod z aplikacji uwierzytelniającej.", code="invalid_otp"
                )
        return cleaned


class CurrentPasswordMixin(forms.Form):
    """[R-11] operacje na koncie wymagają ponownego podania hasła."""

    current_password = forms.CharField(
        label="Obecne hasło", widget=forms.PasswordInput(attrs={"autocomplete": "current-password"})
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_current_password(self):
        pw = self.cleaned_data["current_password"]
        if not self.user.check_password(pw):
            raise forms.ValidationError("Nieprawidłowe hasło.")
        return pw


class EmailChangeForm(CurrentPasswordMixin):
    email = forms.EmailField(label="Nowy adres e-mail", max_length=254)


class MFAEnableForm(CurrentPasswordMixin):
    token = forms.CharField(label="Kod z aplikacji", max_length=8)

    def __init__(self, *args, device=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.device = device

    def clean_token(self):
        token = self.cleaned_data["token"].strip()
        if not self.device.verify_token(token):
            raise forms.ValidationError("Nieprawidłowy kod.")
        return token


class MFADisableForm(CurrentPasswordMixin):
    pass


__all__ = ["RegisterForm", "LoginForm", "EmailChangeForm", "MFAEnableForm", "MFADisableForm", "TOTPDevice"]
