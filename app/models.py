from django.db import models
from django.contrib.auth.models import AbstractUser
from datetime import datetime

class User(AbstractUser):
    is_moderator = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    #name = models.CharField(max_length = 50)

class Task(models.Model):
    name = models.CharField(max_length = 50)
    description = models.CharField(max_length = 200)
    #status
    deadline = models.DateTimeField()
    assignee = models.ForeignKey(to = User, on_delete=models.SET_NULL, null = True)
    #command = models.ForeignKey(to = Command, on_delete=models.CASCADE)  <- раскомментировать, когда будут команды

class Comment(models.Model):
    text = models.CharField(max_length = 200)
    time = models.DateTimeField(auto_now_add = True)
    author = models.ForeignKey(to = User, on_delete=models.SET_NULL, null = True)
    task = models.ForeignKey(to = Task, on_delete=models.CASCADE)

def get_comments(task : Task = None) -> list[Comment]:
    return Comment.objects.using("test").filter(task = task)