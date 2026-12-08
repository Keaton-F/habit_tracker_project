"""Сервисные функции для отправки уведомлений через Telegram Bot API."""

import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def send_telegram_message(chat_id: str, message: str) -> bool:
    """Отправляет текстовое сообщение пользователю в Telegram по его chat_id."""
    token = settings.TELEGRAM_BOT_TOKEN
    if not token or not chat_id:
        logger.warning("Не задан TELEGRAM_BOT_TOKEN или tg_chat_id пользователя.")
        return False

    base_url = "https://api.telegram.org"
    url = f"{base_url}/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except requests.RequestException as exc:
        logger.error("Ошибка при отправке сообщения в Telegram: %s", exc)
        return False
