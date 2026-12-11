"""Сериализаторы приложения habits."""

from typing import Any

from rest_framework import serializers

from habits.models import Habit
from habits.validators import HabitValidator


class HabitSerializer(serializers.ModelSerializer[Habit]):
    """Сериализатор для модели привычки с проверкой бизнес-правил."""

    class Meta:
        """Метаданные сериализатора привычки."""

        model = Habit
        fields = "__all__"
        read_only_fields = ("user", "last_sent_date")

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """Объединяет текущие данные объекта (при PATCH) с новыми и запускает валидатор."""
        data: dict[str, Any] = {}
        if self.instance is not None:
            data.update(
                {
                    "related_habit": self.instance.related_habit,
                    "reward": self.instance.reward,
                    "duration": self.instance.duration,
                    "is_pleasant": self.instance.is_pleasant,
                    "periodicity": self.instance.periodicity,
                }
            )
        data.update(attrs)
        HabitValidator()(data)
        return attrs
