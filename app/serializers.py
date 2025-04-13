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

    class Meta:
        model = Task
        fields = [
            "id",
            "name",
            "description",
            "status",
            "deadline",
            "assignee",
            "team",
        ]


class StatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = Status
        fields = ["id", "name", "team"]


class TeamSerializer(serializers.ModelSerializer):
    users = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Team
        fields = ["id", "name", "description", "users", "creation_date"]
