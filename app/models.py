from django.db import models
from django.contrib.auth.models import AbstractUser
from datetime import datetime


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


class Status(models.Model):
    name = models.CharField(max_length=32)
    team = models.ForeignKey(to=Team, on_delete=models.CASCADE)

    def __str__(self):
        return self.name


class Task(models.Model):
    name = models.CharField(max_length=50)
    description = models.CharField(max_length=200)
    status = models.ForeignKey(to=Status, on_delete=models.SET_NULL, null=True)
    deadline = models.DateTimeField()
    assignee = models.ForeignKey(to=User, on_delete=models.SET_NULL, null=True)
    team = models.ForeignKey(to=Team, on_delete=models.CASCADE)


class Comment(models.Model):
    text = models.CharField(max_length=200)
    time = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(to=User, on_delete=models.SET_NULL, null=True)
    task = models.ForeignKey(to=Task, on_delete=models.CASCADE)
