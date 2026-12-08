"""Кастомные валидаторы приложения habits."""

from typing import Any

from rest_framework.serializers import ValidationError

from habits.models import Habit


class HabitValidator:
    """Комплексный валидатор бизнес-правил для модели привычки."""

    def __call__(self, attrs: dict[str, Any]) -> None:
        """Проверяет все ограничения при создании и обновлении привычки."""
        related_habit: Habit | None = attrs.get("related_habit")
        reward: str | None = attrs.get("reward")
        duration: int | None = attrs.get("duration")
        is_pleasant: bool = attrs.get("is_pleasant", False)
        periodicity: int | None = attrs.get("periodicity")

        # 1. Исключить одновременный выбор связанной привычки и вознаграждения
        if related_habit and reward:
            raise ValidationError(
                "Нельзя одновременно указывать связанную привычку и вознаграждение."
            )

        # 2. Время выполнения должно быть не больше 120 секунд
        if duration is not None and duration > 120:
            raise ValidationError(
                {"duration": "Время выполнения привычки не может превышать 120 секунд."}
            )

        # 3. В связанные привычки могут попадать только приятные привычки
        if related_habit and not related_habit.is_pleasant:
            raise ValidationError(
                {"related_habit": "В связанные привычки можно добавлять только привычки с признаком приятной."}
            )

        # 4. У приятной привычки не может быть вознаграждения или связанной привычки
        if is_pleasant and (reward or related_habit):
            raise ValidationError(
                "У приятной привычки не может быть вознаграждения или связанной привычки."
            )

        # 5. Нельзя выполнять привычку реже, чем 1 раз в 7 дней (и чаще 1 раза в день)
        if periodicity is not None and (periodicity < 1 or periodicity > 7):
            raise ValidationError(
                {"periodicity": "Периодичность выполнения должна быть от 1 до 7 дней."}
            )
