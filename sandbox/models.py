from django.db import models

from jobs.models import Job


class TestRun(models.Model):
    job = models.ForeignKey(
        Job, on_delete=models.CASCADE, related_name="test_runs"
    )
    attempt = models.PositiveIntegerField()
    passed = models.BooleanField()
    output = models.TextField(blank=True)
    duration_seconds = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return (
            f"TestRun job {self.job_id} "
            f"attempt {self.attempt} passed={self.passed}"
        )