"""Маршруты приложения habits."""

from django.urls import path

from habits.apps import HabitsConfig
from habits.views import (
    HabitCreateAPIView,
    HabitDestroyAPIView,
    HabitListAPIView,
    HabitRetrieveAPIView,
    HabitUpdateAPIView,
    PublicHabitListAPIView,
)

app_name = HabitsConfig.name

urlpatterns = [
    path("habits/", HabitListAPIView.as_view(), name="habit-list"),
    path("habits/public/", PublicHabitListAPIView.as_view(), name="habit-public-list"),
    path("habits/create/", HabitCreateAPIView.as_view(), name="habit-create"),
    path("habits/<int:pk>/", HabitRetrieveAPIView.as_view(), name="habit-detail"),
    path("habits/update/<int:pk>/", HabitUpdateAPIView.as_view(), name="habit-update"),
    path("habits/delete/<int:pk>/", HabitDestroyAPIView.as_view(), name="habit-delete"),
]
