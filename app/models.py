from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    is_moderator = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)


class Team(models.Model):
    users = models.ManyToManyField(
        to=User, through="Participant", related_name="team_users"
    )
    owner = models.ForeignKey(
        to=User, on_delete=models.CASCADE, related_name="team_owner"
    )
    name = models.CharField(max_length=64)
    description = models.TextField(max_length=1024)
    creation_date = models.DateTimeField(auto_now_add=True)


class Participant(models.Model):
    user = models.ForeignKey(to=User, on_delete=models.CASCADE)
    team = models.ForeignKey(to=Team, on_delete=models.CASCADE)
