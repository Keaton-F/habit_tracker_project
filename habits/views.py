"""Контроллеры приложения habits."""

from django.db.models import QuerySet
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.serializers import BaseSerializer

from habits.models import Habit
from habits.paginators import HabitPagination
from habits.permissions import IsOwner
from habits.serializers import HabitSerializer


class HabitListAPIView(generics.ListAPIView[Habit]):
    """Вывод списка привычек текущего пользователя с пагинацией."""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = HabitPagination

    def get_queryset(self) -> QuerySet[Habit]:
        """Возвращает только привычки текущего авторизованного пользователя."""
        user = self.request.user
        if not user.is_authenticated:
            return Habit.objects.none()
        return Habit.objects.filter(user=user).order_by("id")


class PublicHabitListAPIView(generics.ListAPIView[Habit]):
    """Вывод списка публичных привычек всех пользователей (только чтение)."""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = HabitPagination

    def get_queryset(self) -> QuerySet[Habit]:
        """Возвращает все привычки с признаком публичности."""
        return Habit.objects.filter(is_public=True).order_by("id")


class HabitCreateAPIView(generics.CreateAPIView[Habit]):
    """Создание новой привычки текущим пользователем."""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer: BaseSerializer[Habit]) -> None:
        """Привязывает создаваемую привычку к текущему пользователю."""
        serializer.save(user=self.request.user)


class HabitRetrieveAPIView(generics.RetrieveAPIView[Habit]):
    """Просмотр детальной информации о собственной привычке."""

    queryset = Habit.objects.all()
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]


class HabitUpdateAPIView(generics.UpdateAPIView[Habit]):
    """Редактирование собственной привычки."""

    queryset = Habit.objects.all()
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]


class HabitDestroyAPIView(generics.DestroyAPIView[Habit]):
    """Удаление собственной привычки."""

    queryset = Habit.objects.all()
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]
