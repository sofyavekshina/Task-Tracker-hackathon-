from django.contrib.admin.views.decorators import staff_member_required
from django.core.handlers.wsgi import WSGIRequest
import json
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect
from django.urls import reverse
from django.db.models import Q
from django.http import HttpResponse, JsonResponse, HttpRequest, Http404
from rest_framework import viewsets

from app.serializers import (
    TeamSerializer,
    UserSerializer,
    TaskSerializer,
    StatusSerializer,
    CommentSerializer,
)
from app.permissions import IsStaff, IsStaffOrReadOnly
from app.forms import UserRegistrationForm, MakeTeamForm, MakeTaskForm, MakeStatusForm
from app.models import Team, Participant, User, Task, Status, Comment


def get_menu_context(user: User):
    links = [
        (
            "Главная",
            reverse("home"),
        ),
        (
            "Мои Команды",
            reverse("teams"),
        ),
        ("Создать команду", reverse("create_team")),
    ]
    if user.is_staff:
        links.append(("Все команды", reverse("all_teams")))
    return links


class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsStaff]


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsStaff]


class StatusViewSet(viewsets.ModelViewSet):
    queryset = Status.objects.all()
    serializer_class = StatusSerializer
    permission_classes = [IsStaff]


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsStaff]


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsStaff]


def logout_user(request: WSGIRequest):
    logout(request)
    return redirect(reverse("home"))


def index_page(request: WSGIRequest):
    context = {"menu": get_menu_context(request.user)}
    return render(request, "index_page.html", context)


def register(request: WSGIRequest):
    context = {"menu": get_menu_context(request.user)}
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.save()
            login(request, user)
            return redirect("home")
    else:
        form = UserRegistrationForm()
        context["form"] = form
    return render(request, "registration/register.html", context)


class CustomLoginView(LoginView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["menu"] = get_menu_context(self.request.user)
        return context


@login_required
@staff_member_required
def mod_assign(request: WSGIRequest):
    if not request.user.is_admin and not request.user.is_superuser:
        redirect("")
    context = {"menu": get_menu_context(request.user)}
    if request.method == "POST":
        users = request.POST.get("items")
        for username in users.split(","):
            user_model = User.objects.filter(username=username)
            if user_model:
                user = User.objects.get(username=username)
                user.is_moderator = True
                user.is_staff = True
                user.save()
    context["moderators"] = User.objects.filter(Q(is_admin=True) | Q(is_moderator=True))
    return render(request, "mod_assign.html", context)


@login_required
def profile(request: WSGIRequest):
    context = {"menu": get_menu_context(request.user)}
    if request.method == "GET":
        context["tasks"] = Task.objects.filter(assignee=request.user)
    elif request.method == "POST":
        pass
    return render(request, "registration/profile.html", context)


@login_required
def my_teams(request: WSGIRequest):
    context = {"menu": get_menu_context(request.user)}
    context["teams"] = Team.objects.filter(users=request.user)
    return render(request, "my_teams.html", context)


@login_required
@staff_member_required
def all_team(request: WSGIRequest):
    context = {"menu": get_menu_context(request.user)}
    context["teams"] = Team.objects.all()
    return render(request, "my_teams.html", context)


@login_required
def create_team(request: WSGIRequest):
    context = {"menu": get_menu_context(request.user)}
    if request.method == "POST":
        team_target = Team(
            name=request.POST.get("name"),
            description=request.POST.get("description"),
            owner=request.user,
        )
        team_target.save()
        if not request.user.is_staff or not "no_users" in request.POST:
            participant = Participant(team=team_target, user=request.user)
            participant.save()
        return redirect("team", id=team_target.id)
    context["form"] = MakeTeamForm()
    return render(request, "create_team.html", context)


@login_required
def edit_team(request: WSGIRequest, id: int):
    context = {"menu": get_menu_context(request.user)}
    team_target = Team.objects.get(id=id)
    if request.user != team_target.owner and not request.user.is_staff:
        return redirect("team", id)
    context["team"] = Team.objects.get(id=id)
    context["access"] = (
        True
        if request.user == team_target.owner
        or request.user.is_superuser
        or request.user.is_admin
        else None
    )
    if request.method == "POST":
        if request.POST.get("action") == "delete":
            team_target.delete()
            return redirect("teams")
        if request.POST.get("action") == "submit":
            if not request.user.is_staff or request.user in team_target.users.all():
                team_target.name = request.POST.get("name")
                team_target.description = request.POST.get("description")
                team_target.save()
            users = request.POST.get("items")
            for username in users.split(","):
                user_model = User.objects.filter(username=username)
                if user_model:
                    participant = Participant(
                        team=team_target, user=User.objects.get(username=username)
                    )
                    participant.save()
            return redirect("team", id)
        user = User.objects.get(username=request.POST.get("action"))
        if user != request.user:
            if len(Participant.objects.filter(team=team_target, user=user)) < 1:
                participant = Participant.objects.get(team=team_target, user=user)
                participant.delete()
        return redirect("team", id)
    initial_values = {"name": team_target.name, "description": team_target.description}
    context["form"] = MakeTeamForm(initial=initial_values)
    context["users"] = team_target.users.all()
    return render(request, "edit_team.html", context)


@login_required
def team(request: WSGIRequest, id: int):
    context = {"menu": get_menu_context(request.user)}
    team_target = Team.objects.get(id=id)
    context["team"] = team_target
    context["users"] = team_target.users.all()
    context["statuses"] = [
        [s, Task.objects.filter(status=s)]
        for s in Status.objects.filter(team=team_target)
    ]
    print(context["statuses"])
    context["access"] = (
        True if request.user == team_target.owner or request.user.is_staff else False
    )
    return render(request, "team.html", context)


def view_task(request, id):
    context = {"menu": get_menu_context(request.user)}
    task = Task.objects.get(id=id)
    context["task"] = task
    context["id"] = id
    return render(request, "tasks/view_task.html", context)


def create_task(request, id):
    context = {"menu": get_menu_context(request.user)}
    team = Team.objects.get(id=id)
    if request.method == "POST":
        assignee_id = request.POST.get("assignee")
        status_id = request.POST.get("status")
        task = Task(
            name=request.POST.get("name"),
            description=request.POST.get("description"),
            assignee=User.objects.get(id=assignee_id),
            deadline=request.POST.get("deadline"),
            team=team,
            status=Status.objects.get(id=status_id),
        )
        task.save()
        return redirect("team", id)
    context["form"] = MakeTaskForm(team=team)
    return render(request, "tasks/create_task.html", context)


def edit_task(request, id):
    team = Task.objects.get(id=id).team
    context = {"menu": get_menu_context(request.user)}
    task = Task.objects.get(id=id)
    context["task"] = Task.objects.get(id=id)
    if request.method == "POST":
        if request.POST.get("action") == "delete":
            task.delete()
            return redirect("profile")
        task.name = request.POST.get("name")
        task.description = request.POST.get("description")
        assignee_id = request.POST.get("assignee")
        task.assignee = User.objects.get(id=assignee_id)
        task.deadline = request.POST.get("deadline")
        status_id = request.POST.get("status")
        task.status = Status.objects.get(id=status_id)
        task.save()
        return redirect("profile")

    initial_values = {
        "name": task.name,
        "description": task.description,
        "assignee": task.assignee,
        "deadline": task.deadline,
        "status": task.status,
    }
    context["form"] = MakeTaskForm(initial=initial_values, team=team)
    return render(request, "tasks/edit_task.html", context)


def view_comments(request, id):
    context = {"menu": get_menu_context(request.user)}
    task = Task.objects.get(id=id)
    forms = Comment.objects.filter(task=task)
    context["forms"] = forms
    context["id"] = id
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            task = Task.objects.get(id=id)
            comm = Comment(text=data["text"], author=request.user, task=task)
            comm.save()
            return JsonResponse({"message": "Данные успешно приняты!"})
        except json.JSONDecodeError:
            return JsonResponse({"error": "Неверный JSON"}, status=400)
    return render(request, "tasks/comments.html", context)


def create_status(request, id):
    context = {"menu": get_menu_context(request.user)}
    if request.method == "POST":
        status = Status(name=request.POST.get("name"), team=Team.objects.get(id=id))
        status.save()
        return redirect("team", id)
    context["form"] = MakeStatusForm()
    return render(request, "status/create_status.html", context)


def edit_status(request, id):
    context = {"menu": get_menu_context(request.user)}
    status = Status.objects.get(id=id)
    context["status"] = Status.objects.get(id=id)
    if request.method == "POST":
        if request.POST.get("action") == "delete":
            status.delete()
            return redirect("status_list", status.team.id)
        status.name = request.POST.get("name")
        status.save()
        return redirect("status_list", status.team.id)
    initial_values = {"name": status.name}
    context["form"] = MakeStatusForm(initial=initial_values)
    return render(request, "status/edit_status.html", context)


# FINALE
