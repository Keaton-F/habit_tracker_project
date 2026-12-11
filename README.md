# Atomic Habits Tracker API

Бэкенд-часть SPA веб-приложения для трекинга полезных и приятных привычек, вдохновлённого книгой Джеймса Клира «Атомные привычки». Сервис позволяет создавать привычки с проверкой бизнес-правил, делиться публичными привычками с другими пользователями и получать своевременные напоминания в Telegram через отложенные задачи Celery.

![Python](https://shields.io)
![Django](https://shields.io)
![DRF](https://shields.io)
![Coverage](https://shields.io)

## Содержание

- [Технологии](#технологии)
- [Использование](#использование)
- [Разработка](#разработка)
- [Тестирование](#тестирование)
- [To do](#to-do)
- [Команда проекта](#команда-проекта)
- [Источники](#источники)

## Технологии

- **Python 3.13** & **Poetry** — язык разработки и управление зависимостями
- **Django 6.0** & **Django REST Framework** — веб-фреймворк и построение REST API
- **PostgreSQL** — основная реляционная база данных
- **SimpleJWT** — аутентификация и авторизация по JWT-токенам
- **Celery**, **django-celery-beat** & **Redis** — фоновые и периодические задачи для рассылки напоминаний
- **Telegram Bot API** — отправка уведомлений пользователям в мессенджер
- **drf-spectacular** — автоматическая генерация документации OpenAPI (Swagger UI / ReDoc)
- **django-cors-headers** — настройка CORS для взаимодействия с фронтендом
- **Flake8**, **Black**, **Isort**, **Mypy** — контроль качества кода и статическая типизация

## Использование

После запуска сервера интерактивная документация API доступна по адресам:
- **Swagger UI:** `http://127.0.0`
- **ReDoc:** `http://127.0.0`

Основные эндпоинты:
- `POST /register/` — регистрация нового пользователя (с указанием `email`, `password` и `tg_chat_id`)
- `POST /login/` — получение пары JWT-токенов (`access` и `refresh`)
- `GET /habits/` — список привычек текущего пользователя (пагинация по 5 элементов)
- `GET /habits/public/` — список публичных привычек всех пользователей
- `POST /habits/create/` — создание новой привычки с валидацией бизнес-правил
- `GET /habits/<id>/`, `PATCH /habits/update/<id>/`, `DELETE /habits/delete/<id>/` — управление собственной привычкой

## Разработка

### Требования

- Python 3.13+
- Poetry
- PostgreSQL
- Redis (для работы брокера сообщений Celery)

### Установка зависимостей

1. Клонируйте репозиторий и перейдите в директорию проекта:
   ```bash
   git clone https://github.com
   cd habit_tracker_project
   ```

2. Установите зависимости через Poetry:
   ```bash
   poetry install
   ```

3. Создайте файл `.env` в корне проекта на основе шаблона `.env.template` и заполните переменные окружения (настройки БД, Redis, `SECRET_KEY`, `TELEGRAM_BOT_TOKEN` и `CORS_ALLOWED_ORIGINS`).

4. Примените миграции базы данных:
   ```bash
   poetry run python manage.py migrate
   ```

### Запуск Development сервера и фоновых задач

Для полноценной работы сервиса запустите в отдельных терминалах:

1. **Django-сервер:**
   ```bash
   poetry run python manage.py runserver
   ```

2. **Воркер Celery** (на Windows используется пул `eventlet`):
   ```bash
   poetry run celery -A config worker -l info -P eventlet
   ```

3. **Планировщик периодических задач Celery Beat:**
   ```bash
   poetry run celery -A config beat -l info
   ```

## Тестирование

Проект покрыт интеграционными и модульными тестами (`APITestCase`). Покрытие тестами составляет **94%**.

Для запуска тестов и формирования отчёта `coverage` выполните:
```bash
poetry run coverage run --source='habits,users' --omit='*/migrations/*,*/tests.py' manage.py test
poetry run coverage report -m
```

Для проверки стиля кода и статической типизации:
```bash
poetry run flake8
poetry run mypy .
```

## To do

- [x] Реализовать модели пользователей и привычек
- [x] Настроить 5 бизнес-валидаторов для привычек
- [x] Реализовать пагинацию и разграничение прав доступа (свои и публичные привычки)
- [x] Подключить периодическую рассылку напоминаний в Telegram через Celery
- [x] Настроить CORS и документацию Swagger / ReDoc
- [x] Покрыть проект автотестами (94%)

## Команда проекта

- **Keaton-F** — Back-End Python Developer ([GitHub](https://github.com))

## Источники

- Книга Джеймса Клира «Атомные привычки» (2018)
- Официальная документация [Django REST Framework](https://django-rest-framework.org) и [Telegram Bot API](https://telegram.org)
