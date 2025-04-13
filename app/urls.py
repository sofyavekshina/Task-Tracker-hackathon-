from django.urls import path, include
from rest_framework.routers import DefaultRouter
from app.views import (
    TeamViewSet,
    UserViewSet,
    StatusViewSet,
    TaskViewSet,
    CommentViewSet,
)

router = DefaultRouter()
router.register(r"team", TeamViewSet, basename="team")
router.register(r"user", UserViewSet, basename="user")
router.register(r"status", StatusViewSet, basename="status")
router.register(r"task", TaskViewSet, basename="task")
router.register(r"comment", CommentViewSet, basename="comment")

urlpatterns = [
    path("", include(router.urls)),
]
