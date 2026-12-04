import time

from celery import shared_task
from django.utils import timezone

from .models import Job, JobLog


@shared_task(bind=True)
def process_job(self, job_id):
    job = Job.objects.get(pk=job_id)

    job.status = "running"
    job.current_step = "started"
    job.started_at = timezone.now()
    job.celery_task_id = self.request.id
    job.save()

    JobLog.objects.create(
        job=job,
        attempt=1,
        kind="info",
        message="Worker started the job.",
    )

    time.sleep(5)

    JobLog.objects.create(
        job=job,
        attempt=1,
        kind="info",
        message="Practice work finished.",
    )

    job.status = "done"
    job.current_step = "finished"
    job.finished_at = timezone.now()
    job.save()

    return f"Job {job_id} done"