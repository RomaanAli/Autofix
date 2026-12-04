from django.urls import path

from .api_views import  MeView, GithubIssuesView, GithubReposView

urlpatterns = [
    path("me/", MeView.as_view(), name="api-me"),
    path("github/repos/", GithubReposView.as_view(), name="api-github-repos"),
    path("github/repos/<str:owner>/<str:repo>/issues/", GithubIssuesView.as_view(),name="api-github-issues"),
]