from django.contrib.auth.models import User
from django.db import models


class Repository(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    github_url = models.URLField()
    local_path = models.CharField(max_length=255, blank=True)
    default_branch = models.CharField(max_length=100, default="main")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Job(models.Model):
    repository = models.ForeignKey(Repository, on_delete=models.CASCADE)
    owner = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    task_text = models.TextField()
    status = models.CharField (max_length=20, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    issue_number = models.IntegerField(null=True, blank=True)
    issue_url = models.URLField(blank=True)
    tries_used = models.IntegerField(default=0)
    max_tries = models.IntegerField(default=3)
    current_step=models.CharField(max_length=50, default="created")
    feedback_rounds = models.IntegerField(default=0)
    branch = models.CharField(max_length=100, blank=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    pr_url = models.URLField(blank=True)
    pr_number = models.IntegerField(null=True, blank=True)
    pr_state = models.CharField(max_length=20, blank=True)
    error = models.TextField(blank=True)
    celery_task_id =models.CharField(max_length=100, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    started_at= models.DateTimeField(null=True, blank=True)


class JobLog(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    attempt = models.IntegerField(null=True, blank=True)
    kind = models.CharField(max_length=20, default="info")
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class LLMCall(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    attempt = models.IntegerField(null=True, blank=True)
    purpose =models.CharField(max_length=30, default="write_fix")
    model_name= models.CharField (max_length=100)
    input_tokens=models.IntegerField(default=0)
    output_tokens=models.IntegerField(default=0)
    cost = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

class PRComment(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    comment_id = models.BigIntegerField(unique=True)
    author = models.CharField(max_length=100)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_from_agent=models.BooleanField(default=False)
    is_handled= models.BooleanField(default=False)

