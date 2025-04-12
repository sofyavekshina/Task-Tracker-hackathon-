from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    is_moderator = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)

class Comment(models.Model):
    text = models.CharField(max_length = 200)
    time = models.DateTimeField(auto_now_add = True)
    author = models.ForeignKey(to = User, on_delete=models.SET_NULL)
    #task = models.ForeignKey(to = Task, on_delete=models.CASCADE)  <- раскомментировать, когда будут задачи