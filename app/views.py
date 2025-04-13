from django.contrib.admin.views.decorators import staff_member_required
from django.core.handlers.wsgi import WSGIRequest
import json
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.urls import reverse
from app.forms import UserRegistrationForm, MakeTeamForm, MakeTaskForm, MakeStatusForm
from app.models import *
from django.http import HttpResponse, JsonResponse, HttpRequest, Http404

def get_menu_context():
    return [
        (
            "Home",
            reverse("home"),
        ),
        (
            "My Teams",
            reverse("teams"),
        ),
        ("Create Team", reverse("create_team")),
    ]

#_______________________________________________________

def logout_user(request: WSGIRequest):
    logout(request)
    return redirect(reverse("home"))

def index_page(request: WSGIRequest):
    context = {"menu": get_menu_context()}
    return render(request, "index_page.html", context)

def register(request: WSGIRequest):
    context = {"menu": get_menu_context()}
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.save()
            login(
                request, user
            )  # Автоматически авторизуем пользователя после регистрации
            return redirect("home")  # Редирект на главную страницу
    else:
        form = UserRegistrationForm()
        context["form"] = form
    return render(request, "registration/register.html", context)

@staff_member_required
def only_for_staff_page(request: WSGIRequest):
    raise NotImplementedError

@login_required
def profile(request: WSGIRequest):
    context = {"menu": get_menu_context()}
    if request.method == "GET":
        context["tasks"] = Task.objects.filter(assignee=request.user)
    elif request.method == "POST":
        pass
    return render(request, "registration/profile.html", context)

#_______________________________________________________

@login_required
def my_teams(request: WSGIRequest):
    context = {"menu": get_menu_context()}
    context["teams"] = Team.objects.filter(users=request.user)
    return render(request, "my_teams.html", context)

@login_required
def create_team(request: WSGIRequest):
    context = {"menu": get_menu_context()}
    if request.method == "POST":
        team = Team(
            name=request.POST.get("name"), description=request.POST.get("description")
        )
        team.save()
        participant = Participant(team=team, user=request.user)
        participant.save()
        return redirect("team", pk=team.id)
    context["form"] = MakeTeamForm()
    return render(request, "create_team.html", context)

@login_required
def edit_team(request: WSGIRequest, pk: int):
    context = {"menu": get_menu_context()}
    team_target = Team.objects.get(id=pk)
    context["team"] = Team.objects.get(id=pk)
    if request.method == "POST":
        if request.POST.get("action") == "delete":
            team_target.delete()
            return redirect("teams")
        team_target.name = request.POST.get("name")
        team_target.description = request.POST.get("description")
        team_target.save()
        users = request.POST.get("items")
        for user in users.split(","):
            user_model = User.objects.filter(username=user)
            if user_model:
                participant = Participant(
                    team=team_target, user=User.objects.get(username=user)
                )
                participant.save()
        return redirect("team", pk)
    initial_values = {"name": team_target.name, "description": team_target.description}
    context["form"] = MakeTeamForm(initial=initial_values)
    return render(request, "edit_team.html", context)

@login_required
def team(request: WSGIRequest, pk: int):
    context = {"menu": get_menu_context()}
    team_target = Team.objects.get(id=pk)
    context["team"] = team_target
    context["users"] = team_target.users.all()
    return render(request, "team.html", context)

#_______________________________________________________

def task_list(request, id):
    context = {"menu": get_menu_context()}
    team = Team.objects.get(id = id)
    tasks = Task.objects.filter(team = team)
    context["tasks"] = tasks
    context["id"] = id
    return render(request, "tasks/view_tasklist.html", context)

def view_task(request, id):
    context = {"menu": get_menu_context()}
    task = Task.objects.get(id=id)
    context["task"] = task
    context["id"] = id
    return render(request, "tasks/view_task.html", context)

def create_task(request, id): 
    context = {"menu": get_menu_context()}
    team = Team.objects.get(id = id)
    if request.method == "POST":
        assignee_id = request.POST.get("assignee")
        status_id = request.POST.get("status")
        task = Task(
            name=request.POST.get("name"), description=request.POST.get("description"), 
            assignee = User.objects.get(id = assignee_id), deadline = request.POST.get("deadline"),
            team = team, status = Status.objects.get(id = status_id)
        )
        task.save()
        return redirect(f"/team/{id}/tasks")
    context["form"] = MakeTaskForm(team = team)
    return render(request, "tasks/create_task.html", context)

def edit_task(request, id):
    team = Task.objects.get(id = id).team
    context = {"menu": get_menu_context()}
    task = Task.objects.get(id=id)
    context["task"] = Task.objects.get(id=id)
    if request.method == "POST":
        if request.POST.get("action") == "delete":
            task.delete()
            return redirect("/accounts/profile/")    # <- !!!
        task.name = request.POST.get("name")
        task.description = request.POST.get("description")
        assignee_id = request.POST.get("assignee")
        task.assignee = User.objects.get(id = assignee_id)
        task.deadline = request.POST.get("deadline")
        status_id = request.POST.get("status")
        task.status = Status.objects.get(id = status_id)
        task.save()
        return redirect("/accounts/profile/")     # <- !!!
    
    initial_values = {"name": task.name, "description": task.description,
                    "assignee" : task.assignee, "deadline" : task.deadline, "status" : task.status,
            }
    context["form"] = MakeTaskForm(initial=initial_values, team = team)
    return render(request, "tasks/edit_task.html", context)

def view_comments(request, id):
    context = {"menu": get_menu_context()}
    task = Task.objects.get(id = id)
    forms = Comment.objects.filter(task = task)
    context["forms"] = forms
    context["id"] = id
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            task = Task.objects.get(id = id)
            comm = Comment(text = data["text"], author = request.user, task = task)
            comm.save()
            return JsonResponse({"message": "Данные успешно приняты!"})
        except json.JSONDecodeError:
            return JsonResponse({"error": "Неверный JSON"}, status=400)
    return render(request, "tasks/comments.html", context)

#_______________________________________________________
def create_status(request):
    context = {"menu": get_menu_context()}
    if request.method == "POST":
        status = Status( name=request.POST.get("name"), )
        status.save()
        return redirect(f"/statuses")
    context["form"] = MakeStatusForm()
    return render(request, "status/create_status.html", context)

def status_list(request):
    context = {"menu": get_menu_context()}
    statuses = Status.objects.all()
    context["statuses"] = statuses
    return render(request, "status/view_statuslist.html", context)

def view_status(request, id):
    context = {"menu": get_menu_context()}
    status = Status.objects.get(id=id)
    context["status"] = status
    context["id"] = id
    return render(request, "status/view_status.html", context)

def edit_status(request, id):
    context = {"menu": get_menu_context()}
    status = Status.objects.get(id=id)
    context["status"] = Status.objects.get(id=id)
    if request.method == "POST":
        if request.POST.get("action") == "delete":
            status.delete()
            return redirect("/statuses")
        status.name = request.POST.get("name")
        #color
        status.save()
        return redirect("/statuses")
    initial_values = {"name": status.name}
    context["form"] = MakeStatusForm(initial=initial_values)
    return render(request, "status/edit_status.html", context)

"""
    path("status/create", views.create_status, name="create_status"),
    path("statuses", views.status_list, name = "status_list")
    path("status/<int:id>", views.view_status, name = "view_status")
    path("status/<int:id>/edit", views.edit_status, name = "edit_status")
"""