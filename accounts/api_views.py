from rest_framework.permissions import IsAuthenticated

from rest_framework.response import Response

from rest_framework.views import APIView

from .crypto import decrypt_token

import requests

from django.shortcuts import get_object_or_404

from .models import GithubAccount

class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        github = getattr(user, "github_account", None)
        return Response({
            "username": user.username,
            "email": user.email,
            "github_username": github.github_username if github else None,
            "github_id": github.github_id if github else None,
        })

class GithubReposView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        github = request.user.github_account
        token = decrypt_token(github.access_token)
        response = requests.get(
            "https://api.github.com/user/repos",
            headers={"Authorization": f"token {token}"},
            params={"per_page": 100},
             timeout=15,
            )
        return Response(response.json(), status=response.status_code)

class GithubIssuesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, owner, repo):
        github = get_object_or_404(GithubAccount, user=request.user)
        token = decrypt_token(github.access_token)
        response = requests.get(
            f"https://api.github.com/repos/{owner}/{repo}/issues",
            headers={"Authorization": f"token {token}"},
            params={"state": "open", "per_page": 100},
            timeout=15,
        )
        return Response(response.json(), status=response.status_code)