from django.contrib.admin.views.decorators import staff_member_required
from django.core.handlers.wsgi import WSGIRequest
import json
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.urls import reverse
from django.http import HttpResponse, JsonResponse, HttpRequest, Http404
from app.forms import UserRegistrationForm
from app.models import *

def get_menu_context():
    return [
        (
            "Home",
            reverse("home"),
        ),  # reverse() - получает url по названию страницы (urls.py)
    ]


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
        pass
    elif request.method == "POST":
        pass
    return render(request, "registration/profile.html", context)

def view_comments(request, id):
    context = {}
    task = Task.objects.get(id = id)
    forms = get_comments(task)
    context["forms"] = forms
    context["id"] = id
    if request.method == "POST":
        print(123)
        try:
            data = json.loads(request.body)
            task = Task.objects.get(id = id)
            comm = Comment(text = data["text"], author = request.user, task = task)
            comm.save()
            return JsonResponse({"message": "Данные успешно приняты!"})
        except json.JSONDecodeError:
            return JsonResponse({"error": "Неверный JSON"}, status=400)
    return render(request, "pages/comments.html", context)