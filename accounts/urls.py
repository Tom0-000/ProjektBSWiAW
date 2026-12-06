from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("register/", views.register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(redirect_authenticated_user=True),
        name="login",
    ),
    # [W-05/W-06] LogoutView w Django 5 przyjmuje tylko POST i usuwa sesję z bazy.
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    # [W-15] zmiana hasła wymaga podania obecnego hasła.
    path(
        "password_change/",
        auth_views.PasswordChangeView.as_view(),
        name="password_change",
    ),
    path(
        "password_change/done/",
        auth_views.PasswordChangeDoneView.as_view(),
        name="password_change_done",
    ),
]
