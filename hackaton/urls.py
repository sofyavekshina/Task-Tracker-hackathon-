from django.contrib import admin
from django.contrib.auth import views as login_views
from django.urls import path
from app import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.index_page, name="home"),
    path("accounts/login/", login_views.LoginView.as_view(), name="login"),
    path("accounts/registration/", views.register, name="registration"),
    path("accounts/logout/", views.logout_user, name="logout"),
    path("accounts/profile/", views.profile, name="profile"),

    path("team/", views.my_teams, name="teams"),
    path("team/<int:pk>", views.team, name="team"),
    path("team/create/", views.create_team, name="create_team"),
    path("team/<int:pk>/edit", views.edit_team, name="edit_team"),

    path("team/<int:id>/tasks", views.task_list, name="task_list"),
    path("task/<int:id>", views.view_task, name="view_task"),
    path("team/<int:id>/task/create/", views.create_task, name="create_task"),
    path("task/<int:id>/edit", views.edit_task, name="edit_task"),

    path("task/<int:id>/comments", views.view_comments, name="comments"),
    """
    path("status/create", views.create_status, name="create_status"),
    path("statuses", views.status_list, name = "status_list")
    path("status/<int:id>", views.view_status, name = "view_status")
    path("status/<int:id>/edit", views.edit_status, name = "edit_status")
    """
]
