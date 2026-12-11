"""Модели приложения habits для управления полезными и приятными привычками."""

from django.conf import settings
from django.db import models


class Habit(models.Model):
    """Модель привычки по методике «Атомные привычки»."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="habits",
        verbose_name="Создатель привычки",
    )
    place = models.CharField(max_length=255, verbose_name="Место выполнения")
    time = models.TimeField(verbose_name="Время выполнения")
    action = models.CharField(max_length=255, verbose_name="Действие")
    is_pleasant = models.BooleanField(default=False, verbose_name="Признак приятной привычки")
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="main_habits",
        verbose_name="Связанная привычка",
    )
    periodicity = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Периодичность (в днях)",
    )
    reward = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Вознаграждение",
    )
    duration = models.PositiveSmallIntegerField(
        default=60,
        verbose_name="Время на выполнение (в секундах)",
    )
    is_public = models.BooleanField(default=False, verbose_name="Признак публичности")
    last_sent_date = models.DateField(
        blank=True,
        null=True,
        verbose_name="Дата последнего уведомления",
    )

    class Meta:
        """Метаданные модели привычки."""

        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["id"]

    def __str__(self) -> str:
        """Возвращает строковое представление привычки в формате из книги."""
        return f"Я буду {self.action} в {self.time} в {self.place}"
