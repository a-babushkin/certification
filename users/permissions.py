from rest_framework import permissions


class IsActive(permissions.BasePermission):
    """Проверяет, является ли текущий пользователь активным"""

    def has_object_permission(self, request, view, obj):
        return request.user.is_active
