"""Кастомные классы разрешений приложения habits."""

from typing import Any

from rest_framework import permissions
from rest_framework.request import Request
from rest_framework.views import APIView


class IsOwner(permissions.BasePermission):
    """Проверяет, является ли текущий пользователь создателем привычки."""

    def has_object_permission(self, request: Request, view: APIView, obj: Any) -> bool:
        """Возвращает True, если владелец привычки совпадает с текущим пользователем."""
        return bool(obj.user == request.user)
