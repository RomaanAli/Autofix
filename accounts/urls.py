from django.urls import path

from .views import github_callback, github_login , github_logout


urlpatterns = [
    path("github/login/", github_login, name="github-login-own"),
    path("github/login/callback/", github_callback, name="github-callback-own"),
    path("github/logout/", github_logout, name="github-logout-own"),

]
