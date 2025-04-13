from django.urls import path, include
from rest_framework.routers import DefaultRouter
from app.views import TeamViewSet, UserViewSet

router = DefaultRouter()
router.register(r"team", TeamViewSet, basename="team")
router.register(r"user", UserViewSet, basename="user")

urlpatterns = [
    path("", include(router.urls)),
]
