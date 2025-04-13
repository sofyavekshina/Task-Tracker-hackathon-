from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Team, Task, Status, Participant

from datetime import datetime


class UserRegistrationForm(UserCreationForm):
    username = forms.CharField(required=True, label="Имя пользователя")
    email = forms.EmailField(required=True, label="Email")
    first_name = forms.CharField(required=True, label="Имя")
    last_name = forms.CharField(required=True, label="Фамилия")

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "password1",
            "password2",
        ]


class MakeTeamForm(forms.Form):
    name = forms.CharField(max_length=64, required=True, label="Название")
    description = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 5}), required=True, label="Описание"
    )

    class Meta:
        model = Team
        fields = ["name", "description"]


class MakeTaskForm(forms.Form):
    name = forms.CharField(max_length=50, required=True, label="Имя")
    description = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 5}), required=True, label="Описание"
    )
    deadline = forms.DateField(
        widget=forms.DateInput(
            attrs={"type": "date", "min": datetime.now().strftime("%Y-%m-%d")},
            format="%Y-%m-%d",
        ),
        required=False,
        label="Крайний срок",
        input_formats=["Y-m-d"],
    )
    assignee = forms.ModelChoiceField(
        queryset=User.objects.none(), label="Назначить работника"
    )
    status = forms.ModelChoiceField(
        queryset=Status.objects.filter(), label="Установить статус"
    )

    class Meta:
        model = Task
        fields = ["name", "description", "assignee", "deadline"]

    def __init__(self, *args, **kwargs):
        team = kwargs.pop("team", None)
        super().__init__(*args, **kwargs)
        self.fields["assignee"].queryset = User.objects.filter(participant__team=team)


class MakeStatusForm(forms.Form):
    name = forms.CharField(max_length=64, required=True, label="Name")
    # color

    class Meta:
        model = Status
        fields = ["name", "description"]
