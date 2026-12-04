from django.conf import settings
from django.db import models

class GithubAccount(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="github_account",
    )
    github_id= models.IntegerField(unique=True)
    github_username = models.CharField(max_length=100)
    access_token= models.CharField(max_length=255)
    created_at =models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.github_username
