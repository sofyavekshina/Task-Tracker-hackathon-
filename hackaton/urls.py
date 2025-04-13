from django.contrib import admin
from django.urls import path, include
from app import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("mod_assign/", views.mod_assign, name="mod_assing"),
    path("", views.index_page, name="home"),
    path("accounts/login/", views.CustomLoginView.as_view(), name="login"),
    path("accounts/registration/", views.register, name="registration"),
    path("accounts/logout/", views.logout_user, name="logout"),
    path("accounts/profile/", views.profile, name="profile"),
    path("team/", views.my_teams, name="teams"),
    path("team/<int:id>", views.team, name="team"),
    path("team/all", views.all_team, name="all_teams"),
    path("team/create/", views.create_team, name="create_team"),
    path("team/<int:id>/edit", views.edit_team, name="edit_team"),
    path("team/<int:id>/task/create/", views.create_task, name="create_task"),
    path("task/<int:id>", views.view_task, name="view_task"),
    path("task/<int:id>/edit", views.edit_task, name="edit_task"),
    path("task/<int:id>/comments", views.view_comments, name="comments"),
    path("team/<int:id>/status/create", views.create_status, name="create_status"),
    path("status/<int:id>/edit", views.edit_status, name="edit_status"),
    path("api/", include("app.urls")),
]
