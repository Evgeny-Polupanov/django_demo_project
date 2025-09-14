from rest_framework import permissions


class IsNotBanned(permissions.BasePermission):
    """Разрешение на работу с API если пользователь не забанен."""
    message = "You're banned from accessing this API."

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and not request.user.is_banned
