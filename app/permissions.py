from rest_framework.permissions import BasePermission


class IsStaff(BasePermission):

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_staff)


class IsStaffOrReadOnly(BasePermission):

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True

        return request.user and request.user.is_staff
