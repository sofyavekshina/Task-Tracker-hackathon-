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
    path("tasks/<int:id>/comments", views.view_comments, name="comments"),
    #path("tasks/<int:id>/write_comment", views.write_comment, name="to_comment"),
]
