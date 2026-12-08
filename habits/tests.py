"""Автотесты для приложения habits (CRUD, валидаторы, пагинация, права доступа и Telegram-рассылка)."""

from datetime import time, timedelta
from typing import Any
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit
from habits.services import send_telegram_message
from habits.tasks import send_habit_reminders
from users.models import User


class HabitAPITestCase(APITestCase):
    """Тестирование эндпоинтов, валидаторов, пагинации и прав доступа для привычек."""

    def setUp(self) -> None:
        """Создает двух пользователей и базовые привычки для тестов."""
        self.user1 = User.objects.create(email="user1@sky.pro", tg_chat_id="123456789")
        self.user2 = User.objects.create(email="user2@sky.pro")

        self.pleasant_habit = Habit.objects.create(
            user=self.user1,
            place="Дома",
            time=time(20, 0),
            action="Принять теплую ванну",
            is_pleasant=True,
            duration=60,
            is_public=False,
        )
        self.useful_habit = Habit.objects.create(
            user=self.user1,
            place="Парк",
            time=time(8, 0),
            action="Пробежка",
            is_pleasant=False,
            related_habit=self.pleasant_habit,
            periodicity=1,
            duration=90,
            is_public=True,
        )

    def test_habit_list_and_pagination(self) -> None:
        """Проверяет вывод списка привычек текущего пользователя и пагинацию по 5 элементов."""
        for idx in range(5):
            Habit.objects.create(
                user=self.user1,
                place="Дом",
                time=time(10, idx),
                action=f"Привычка {idx}",
            )

        self.client.force_authenticate(user=self.user1)
        url = reverse("habits:habit-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 7)
        self.assertEqual(len(response.data["results"]), 5)

        # Второй пользователь не видит приватные привычки первого в своем списке
        self.client.force_authenticate(user=None)
        self.client.force_authenticate(user=self.user2)
        response_u2 = self.client.get(url)
        self.assertEqual(response_u2.data["count"], 0)

    def test_public_habits_list(self) -> None:
        """Проверяет вывод списка публичных привычек для любого авторизованного пользователя."""
        self.client.force_authenticate(user=self.user2)
        url = reverse("habits:habit-public-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["action"], "Пробежка")

    def test_habit_create_and_validators(self) -> None:
        """Проверяет успешное создание привычки и срабатывание всех 5 валидаторов."""
        self.client.force_authenticate(user=self.user1)
        url = reverse("habits:habit-create")

        # 1. Успешное создание с вознаграждением
        valid_data = {
            "place": "Офис",
            "time": "12:00:00",
            "action": "Выпить стакан воды",
            "reward": "Съесть яблоко",
            "duration": 30,
            "periodicity": 2,
        }
        res_ok = self.client.post(url, valid_data, format="json")
        self.assertEqual(res_ok.status_code, status.HTTP_201_CREATED)

        # 2. Ошибка: одновременно related_habit и reward
        both_data = {
            **valid_data,
            "related_habit": self.pleasant_habit.pk,
        }
        self.assertEqual(self.client.post(url, both_data, format="json").status_code, status.HTTP_400_BAD_REQUEST)

        # 3. Ошибка: время выполнения > 120 секунд
        long_data = {**valid_data, "duration": 150}
        self.assertEqual(self.client.post(url, long_data, format="json").status_code, status.HTTP_400_BAD_REQUEST)

        # 4. Ошибка: в related_habit указана не приятная привычка
        non_pleasant_rel = {
            "place": "Дом",
            "time": "15:00:00",
            "action": "Читать",
            "related_habit": self.useful_habit.pk,
        }
        self.assertEqual(
            self.client.post(url, non_pleasant_rel, format="json").status_code, status.HTTP_400_BAD_REQUEST
        )

        # 5. Ошибка: у приятной привычки указано вознаграждение
        pleasant_with_reward = {
            "place": "Дом",
            "time": "19:00:00",
            "action": "Медитация",
            "is_pleasant": True,
            "reward": "Чай",
        }
        self.assertEqual(
            self.client.post(url, pleasant_with_reward, format="json").status_code, status.HTTP_400_BAD_REQUEST
        )

        # 6. Ошибка: периодичность > 7 дней
        rare_data = {**valid_data, "periodicity": 10}
        self.assertEqual(self.client.post(url, rare_data, format="json").status_code, status.HTTP_400_BAD_REQUEST)

    def test_habit_retrieve_update_delete_permissions(self) -> None:
        """Проверяет просмотр, редактирование и удаление привычки владельцем и запрет для чужого."""
        detail_url = reverse("habits:habit-detail", args=[self.useful_habit.pk])
        update_url = reverse("habits:habit-update", args=[self.useful_habit.pk])
        delete_url = reverse("habits:habit-delete", args=[self.useful_habit.pk])

        # Чужой пользователь получает 403
        self.client.force_authenticate(user=self.user2)
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(
            self.client.patch(update_url, {"place": "Лес"}, format="json").status_code, status.HTTP_403_FORBIDDEN
        )
        self.assertEqual(self.client.delete(delete_url).status_code, status.HTTP_403_FORBIDDEN)

        # Владелец успешно просматривает, обновляет и удаляет
        self.client.force_authenticate(user=None)
        self.client.force_authenticate(user=self.user1)
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.client.patch(update_url, {"place": "Лес"}, format="json").status_code, status.HTTP_200_OK
        )
        self.assertEqual(self.client.delete(delete_url).status_code, status.HTTP_204_NO_CONTENT)

    @patch("habits.services.requests.post")
    def test_telegram_service_and_celery_task(self, mock_post: Any) -> None:
        """Проверяет отправку сообщения в Telegram и периодическую задачу напоминаний."""
        mock_post.return_value.status_code = 200
        mock_post.return_value.raise_for_status.return_value = None

        with self.settings(TELEGRAM_BOT_TOKEN="test_token"):
            # Прямой вызов сервиса
            self.assertTrue(send_telegram_message("123456789", "Тестовое сообщение"))

            # Настраиваем время привычки на прошлое относительно текущего времени, чтобы задача ее подхватила
            now_local = timezone.localtime(timezone.now())
            past_time = (now_local - timedelta(minutes=5)).time()
            self.useful_habit.time = past_time
            self.useful_habit.last_sent_date = None
            self.useful_habit.save()

            sent = send_habit_reminders()
            self.assertGreaterEqual(sent, 1)

            # Повторный запуск в тот же день не должен отправлять дубликат
            self.useful_habit.refresh_from_db()
            self.assertEqual(self.useful_habit.last_sent_date, now_local.date())
