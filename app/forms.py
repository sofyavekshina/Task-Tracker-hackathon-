from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Team


class UserRegistrationForm(UserCreationForm):
    username = forms.CharField(required=True, label="Username")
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
    name = forms.CharField(max_length=64, required=True, label="Name")
    description = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 5}), required=True, label="Description"
    )

    class Meta:
        model = Team
        fields = ["name", "description"]
