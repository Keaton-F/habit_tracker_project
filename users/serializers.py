"""Сериализаторы приложения users."""

from typing import Any

from rest_framework import serializers

from users.models import User


class UserSerializer(serializers.ModelSerializer[User]):
    """Сериализатор для регистрации и управления профилем пользователя."""

    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        """Метаданные сериализатора пользователя."""

        model = User
        fields = ("id", "email", "password", "tg_chat_id")

    def create(self, validated_data: dict[str, Any]) -> User:
        """Создает нового пользователя с хэшированием пароля."""
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
