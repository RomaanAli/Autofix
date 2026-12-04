from django.urls import path

from .api_views import JobListCreateView , JobLogView, JobDetailView
from .api_views import JobApproveView, JobCancelView


urlpatterns = [
    path("", JobListCreateView.as_view(), name="job-list-create"),
    path("<int:pk>/", JobDetailView.as_view(), name="job-detail"),
    path("<int:pk>/logs/", JobLogView.as_view(), name="job-logs"),
    path("<int:pk>/approve/", JobApproveView.as_view(), name="job-approve"),
    path("<int:pk>/cancel/", JobCancelView.as_view(), name="job-cancel"),
]