from rest_framework import serializers
from app.models import Team, User, Status, Task, Comment


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username"]


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ["id", "text", "time", "author", "task"]


class TaskSerializer(serializers.ModelSerializer):
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "name",
            "description",
            "status",
            "comments",
            "deadline",
            "assignee",
            "team",
        ]


class StatusSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Status
        fields = ["id", "name", "tasks", "team"]


class TeamSerializer(serializers.ModelSerializer):
    statuses = StatusSerializer(many=True, read_only=True)
    users = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Team
        fields = ["id", "name", "description", "users", "statuses", "creation_date"]
