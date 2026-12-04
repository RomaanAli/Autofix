from .models import Job
from rest_framework import serializers

from .models import Job , JobLog

class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = [
            "id",
            "repository",
            "owner",
            "task_text",
            "issue_number",
            "issue_url",
            "status",
            "current_step",
            "tries_used",
            "max_tries",
            "feedback_rounds",
            "branch",
            "pr_url",
            "pr_number",
            "pr_state",
            "total_cost",
            "error",
            "celery_task_id",
            "started_at",
            "finished_at",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "status",
            "current_step",
            "tries_used",
            "max_tries",
            "feedback_rounds",
            "branch",
            "pr_url",
            "pr_number",
            "pr_state",
            "total_cost",
            "error",
            "celery_task_id",
            "started_at",
            "finished_at",
            "created_at",
        ]


class JobLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobLog
        fields = [
            "id",
            "job",
            "attempt",
            "kind",
            "message",
            "created_at",
        ]
        read_only_fields = fields