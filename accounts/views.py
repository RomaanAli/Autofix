import secrets

from urllib.parse import  urlencode

import requests

from django.conf import settings

from django.http import HttpResponse, HttpResponseBadRequest

from django.shortcuts import  redirect

from django.contrib.auth import get_user_model, login, logout

from .models import GithubAccount

from .crypto import encrypt_token


def github_login(request):
    state=secrets.token_urlsafe(32)
    request.session["github_oauth_state"] = state

    params ={
        "client_id": settings.GITHUB_CLIENT_ID,
        "redirect_uri": settings.GITHUB_REDIRECT_URI,
        "scope": "repo",
        "state":state,
    }

    url = "https://github.com/login/oauth/authorize?" + urlencode(params)

    return redirect(url)


def github_callback(request):

    if request.GET.get("error"):
        return HttpResponse("Github login is cancelled.",status =400)

    state =request.GET.get("state")
    if  not state or state != request.session.get("github_oauth_state"):
        return HttpResponseBadRequest("State does not match")

    code = request.GET.get("code")
    if not code:
        return HttpResponseBadRequest("No code from Github.")

    token_response = requests.post(
        "https://github.com/login/oauth/access_token",
        data={
            "client_id": settings.GITHUB_CLIENT_ID,
            "client_secret": settings.GITHUB_CLIENT_SECRET,
            "code": code,
            "redirect_uri": settings.GITHUB_REDIRECT_URI,
        },
        headers={"Accept": "application/json"},
        timeout=15,
    )

    access_token = token_response.json().get("access_token")
    if not access_token:
        return HttpResponse("Github login is cancelled.",status =400)

    profile_response = requests.get(
        "https://api.github.com/user",
        headers={
            "Authorization": f"token {access_token}",
            "Accept": "application/vnd.github.v3+json",
        }
    )

    profile = profile_response.json()
    github_username = profile.get("login")
    if not github_username:
        return HttpResponseBadRequest("No username from Github.")

    User = get_user_model()
    user, _ = User.objects.get_or_create(
        username=github_username,
        defaults={"email": profile.get("email") or ""},
    )

    GithubAccount.objects.update_or_create(
        user=user,
        defaults={
            "github_id": profile.get("id"),
            "github_username": github_username,
            "access_token": encrypt_token(access_token),
        },
    )

    login(request, user)
    return redirect("/")


def github_logout(request):
    logout(request)
    return HttpResponse("You are logged out. <a href='/accounts/github/login/'>Login again with GitHub</a>")

