from django.contrib import admin

from .models import Job, JobLog, LLMCall, PRComment, Repository

admin.site.register(Repository)
admin.site.register(Job)
admin.site.register(JobLog)
admin.site.register(LLMCall)
admin.site.register(PRComment)