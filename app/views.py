from django.contrib.admin.views.decorators import staff_member_required
from django.core.handlers.wsgi import WSGIRequest

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect
from django.urls import reverse
from django.db.models import Q
from rest_framework import viewsets
from django.core.mail import send_mail
from django.http import HttpResponse
from app.serializers import TeamSerializer, UserSerializer
from app.permissions import IsStaff, IsStaffOrReadOnly
from app.forms import UserRegistrationForm, MakeTeamForm
from app.models import Team, Participant, User


def get_menu_context(user: User):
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
        (("All Teams", reverse("all_teams")) if user.is_staff else (None, None)),
    ]


class TeamViewSet(viewsets.ModelViewSet):
    serializer_class = TeamSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Team.objects.all()
        return Team.objects.filter(users=user)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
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
            login(
                request, user
            )  # Автоматически авторизуем пользователя после регистрации
            send_email(request)
            return redirect("home")  # Редирект на главную страницу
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
        pass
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
        return redirect("team", pk=team_target.id)
    context["form"] = MakeTeamForm()
    return render(request, "create_team.html", context)


@login_required
def edit_team(request: WSGIRequest, pk: int):
    context = {"menu": get_menu_context(request.user)}
    team_target = Team.objects.get(id=pk)
    if request.user != team_target.owner and not request.user.is_staff:
        return redirect("team", pk)
    context["team"] = Team.objects.get(id=pk)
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
            return redirect("team", pk)
        user = User.objects.get(username=request.POST.get("action"))
        if user != request.user:
            participant = Participant.objects.get(team=team_target, user=user)
            participant.delete()
        return redirect("team", pk)
    initial_values = {"name": team_target.name, "description": team_target.description}
    context["form"] = MakeTeamForm(initial=initial_values)
    context["users"] = team_target.users.all()
    return render(request, "edit_team.html", context)


@login_required
def team(request: WSGIRequest, pk: int):
    context = {"menu": get_menu_context(request.user)}
    team_target = Team.objects.get(id=pk)
    context["team"] = team_target
    context["users"] = team_target.users.all()
    context["access"] = (
        True if request.user == team_target.owner or request.user.is_staff else False
    )
    return render(request, "team.html", context)


@login_required
def send_email(request):
    try:
        send_mail(
            subject='Добро пожаловать в TaskTracker!',
            message='Спасибо за регистрацию!',
            from_email=None,
            recipient_list=[request.user.email],
            fail_silently=False,  # Выводить ошибки, если отправка не удалась
        )
        return HttpResponse("Письмо отправлено!")
    except Exception as er:
        return HttpResponse(f"Ошибка: {er}")