"""Периодические задачи Celery для рассылки напоминаний о привычках."""

from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from habits.services import send_telegram_message


@shared_task
def send_habit_reminders() -> int:
    """Проверяет привычки, время которых наступило, и отправляет напоминания в Telegram."""
    now = timezone.localtime(timezone.now())
    today = now.date()
    current_time = now.time()

    habits = Habit.objects.select_related("user", "related_habit").filter(
        user__tg_chat_id__isnull=False,
        time__lte=current_time,
    )

    sent_count = 0
    for habit in habits:
        if habit.last_sent_date is not None:
            days_passed = (today - habit.last_sent_date).days
            if days_passed < habit.periodicity:
                continue

        user_chat_id = habit.user.tg_chat_id if habit.user else None
        if not user_chat_id:
            continue

        message = f"Напоминание о привычке!\nЯ буду {habit.action} в {habit.time.strftime('%H:%M')} в {habit.place}."
        if habit.reward:
            message += f"\nВознаграждение: {habit.reward}"
        elif habit.related_habit:
            message += f"\nПриятная привычка после: {habit.related_habit.action}"

        if send_telegram_message(user_chat_id, message):
            habit.last_sent_date = today
            habit.save(update_fields=["last_sent_date"])
            sent_count += 1

    return sent_count
