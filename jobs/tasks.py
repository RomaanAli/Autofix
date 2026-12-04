from pathlib import Path

from celery import shared_task
from django.conf import settings
from django.utils import timezone

from accounts.crypto import decrypt_token
from accounts.models import GithubAccount
from sandbox.docker_runner import run_tests
from sandbox.models import TestRun
from .apply_fix import apply_fix
from .github_client import clone_repo
from .models import Job, JobLog


def _log(job, attempt, message, kind="info"):
    JobLog.objects.create(job=job, attempt=attempt, kind=kind, message=message)


@shared_task(bind=True)
def process_job(self, job_id):
    job = Job.objects.get(pk=job_id)
    attempt = job.tries_used + 1
    job.status = "running"
    job.current_step = "started"
    job.started_at = timezone.now()
    job.celery_task_id = self.request.id
    job.save()
    _log(job, attempt, "Worker started the job.")

    try:
        github = GithubAccount.objects.get(user=job.owner)
        token = decrypt_token(github.access_token)
        repo = job.repository
        dest = Path(settings.BASE_DIR) / "repos" / f"job-{job.id}"
        clone_repo(repo.github_url, token, str(dest))
        repo.local_path = str(dest)
        repo.save()
        job.current_step = "cloned"
        job.save()
        _log(job, attempt, f"Cloned a copy to {dest}.")

        practice_file = dest / "practice_add.py"
        practice_file.write_text("def add(a, b):\n    return a - b\n")
        (dest / "test_practice_add.py").write_text(
            "from practice_add import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
        )
        apply_fix(practice_file, job.task_text)
        job.current_step = "fixed"
        job.save()
        _log(job, attempt, "Groq wrote the fix into the copy.")

        passed, output, duration = run_tests(str(dest))
        TestRun.objects.create(
            job=job, attempt=attempt, passed=passed,
            output=output, duration_seconds=duration,
        )
        _log(job, attempt, output, kind="test_output")
        job.tries_used = attempt
        if passed:
            job.status = "awaiting_review"
            job.current_step = "awaiting_review"
            job.finished_at = timezone.now()
            job.save()
            _log(job, attempt, "Tests passed. Fix is waiting for review.")
            return f"Job {job_id} awaiting review"
        job.status = "failed"
        job.current_step = "tests_failed"
        job.finished_at = timezone.now()
        job.error = output[:500]
        job.save()
        _log(job, attempt, "Tests failed. No more tries in this version.")
        return f"Job {job_id} failed"
    except Exception as exc:
        job.status = "failed"
        job.current_step = "error"
        job.finished_at = timezone.now()
        job.error = str(exc)[:500]
        job.save()
        _log(job, attempt, f"Worker failed: {exc}")
        return f"Job {job_id} failed: {exc}"