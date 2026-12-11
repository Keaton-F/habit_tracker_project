"""Классы пагинации приложения habits."""

from rest_framework.pagination import PageNumberPagination


class HabitPagination(PageNumberPagination):
    """Пагинатор для вывода списка привычек (по 5 элементов на страницу)."""

    page_size = 5
    page_size_query_param = "page_size"
    max_page_size = 50
