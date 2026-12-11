"""Автотесты для приложения users (регистрация и получение JWT-токена)."""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


class UserAuthTestCase(APITestCase):
    """Тестирование регистрации и авторизации пользователей."""

    def test_register_and_login(self) -> None:
        """Проверяет регистрацию пользователя с tg_chat_id и получение JWT-токенов."""
        register_url = reverse("users:register")
        data = {
            "email": "student@sky.pro",
            "password": "StrongPassword123!",
            "tg_chat_id": "987654321",
        }
        reg_res = self.client.post(register_url, data, format="json")
        self.assertEqual(reg_res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="student@sky.pro").exists())

        login_url = reverse("users:login")
        login_res = self.client.post(
            login_url,
            {"email": "student@sky.pro", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_res.data)
        self.assertIn("refresh", login_res.data)
