from rest_framework import generics , status
from rest_framework.permissions import IsAuthenticated

from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Job, JobLog
from .serializers import JobSerializer, JobLogSerializer

from .tasks import process_job

class JobListCreateView(generics.ListCreateAPIView):
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Job.objects.filter(owner=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        job = serializer.save(owner=self.request.user)
        process_job.delay(job.id)


class JobDetailView(generics.RetrieveAPIView):
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Job.objects.filter(owner=self.request.user)


class JobLogView(generics.ListAPIView):
    serializer_class = JobLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        job = get_object_or_404(
            Job, pk=self.kwargs["pk"], owner=self.request.user
        )
        return JobLog.objects.filter(job=job).order_by("created_at")


class JobApproveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        job = get_object_or_404(Job, pk=pk, owner=request.user)
        if job.status != "awaiting_review":
            return Response(
                {"detail": "Job is not awaiting review."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        job.status = "done"
        job.save()
        JobLog.objects.create(
            job=job, attempt=job.tries_used, kind="review",
            message="Approved by user.",
        )
        return Response(JobSerializer(job).data)


class JobCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        job = get_object_or_404(Job, pk=pk, owner=request.user)
        if job.status not in ["pending", "running"]:
            return Response(
                {"detail": "Only a pending or running job can be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        job.status = "cancelled"
        job.save()
        return Response(JobSerializer(job).data)