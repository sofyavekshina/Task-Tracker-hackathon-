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
    path("team/<int:pk>", views.team, name="team"),
    path("team/all", views.all_team, name="all_teams"),
    path("team/create/", views.create_team, name="create_team"),
    path("team/<int:pk>/edit", views.edit_team, name="edit_team"),
    path("api/", include("app.urls")),

    path('send-email/', views.send_email, name='send_email'),
]
