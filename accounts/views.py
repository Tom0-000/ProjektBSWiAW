import base64
import io
import logging

import qrcode
import qrcode.image.svg
from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods
from django_otp.plugins.otp_totp.models import TOTPDevice

from .forms import EmailChangeForm, MFADisableForm, MFAEnableForm, RegisterForm
from .middleware import client_ip, safe_for_log

security_log = logging.getLogger("security")


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("post_list")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")  # [W-05] nowy identyfikator sesji
        return redirect("post_list")
    return render(request, "registration/register.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def account(request):
    # Ustawienia konta. Zmiana e-maila wymaga ponownego podania hasła [R-11].
    form = EmailChangeForm(request.POST or None, user=request.user, initial={"email": request.user.email})
    if request.method == "POST" and form.is_valid():
        request.user.email = form.cleaned_data["email"]
        request.user.save(update_fields=["email"])
        security_log.info("email_changed user=%s ip=%s", safe_for_log(request.user.get_username()), client_ip(request))
        messages.success(request, "Adres e-mail zmieniony.")
        return redirect("account")
    has_mfa = TOTPDevice.objects.filter(user=request.user, confirmed=True).exists()
    return render(request, "accounts/account.html", {"form": form, "has_mfa": has_mfa})


def _qr_data_uri(url: str) -> str:
    img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage)
    buf = io.BytesIO()
    img.save(buf)
    return "data:image/svg+xml;base64," + base64.b64encode(buf.getvalue()).decode()


@login_required
@require_http_methods(["GET", "POST"])
def mfa_setup(request):
    # [R-03] Włączenie TOTP: skan kodu QR, potwierdzenie kodem i hasłem.
    if TOTPDevice.objects.filter(user=request.user, confirmed=True).exists():
        return redirect("account")
    device, _ = TOTPDevice.objects.get_or_create(
        user=request.user, confirmed=False, defaults={"name": "default"}
    )
    form = MFAEnableForm(request.POST or None, user=request.user, device=device)
    if request.method == "POST" and form.is_valid():
        device.confirmed = True
        device.save(update_fields=["confirmed"])
        security_log.info("mfa_enabled user=%s ip=%s", safe_for_log(request.user.get_username()), client_ip(request))
        messages.success(request, "MFA włączone.")
        return redirect("account")
    # Sekret w formie tekstowej (base32) na wypadek braku skanera QR
    import base64 as b64

    secret = b64.b32encode(device.bin_key).decode()
    return render(
        request,
        "accounts/mfa_setup.html",
        {"form": form, "qr": _qr_data_uri(device.config_url), "secret": secret},
    )


@login_required
@require_http_methods(["GET", "POST"])
def mfa_disable(request):
    form = MFADisableForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        TOTPDevice.objects.filter(user=request.user).delete()
        security_log.warning("mfa_disabled user=%s ip=%s", safe_for_log(request.user.get_username()), client_ip(request))
        messages.success(request, "MFA wyłączone.")
        return redirect("account")
    return render(request, "accounts/mfa_disable.html", {"form": form})

class PasswordChange(auth_views.PasswordChangeView):
    #Jak wbudowany widok, ale zapisuje zmianę hasła w logu (W-30)

    def form_valid(self, form):
        response = super().form_valid(form)
        security_log.info(
            "password_changed user=%s ip=%s",
            safe_for_log(self.request.user.get_username()),
            client_ip(self.request),
        )
        return response
