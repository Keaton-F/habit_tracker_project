# Atomic Habits Tracker API

Бэкенд-часть SPA веб-приложения для трекинга полезных и приятных привычек, вдохновлённого книгой Джеймса Клира «Атомные привычки». Сервис позволяет создавать привычки с проверкой бизнес-правил, делиться публичными привычками с другими пользователями и получать своевременные напоминания в Telegram через отложенные задачи Celery.

![Python](https://shields.io)
![Django](https://shields.io)
![DRF](https://shields.io)
![Docker](https://shields.io)
![Coverage](https://shields.io)

## Содержание

- [Технологии](#технологии)
- [Использование](#использование)
- [Запуск через Docker Compose](#запуск-через-docker-compose)
- [Локальная разработка без Docker](#локальная-разработка-без-docker)
- [Тестирование и контроль качества](#тестирование-и-контроль-качества)
- [CI/CD и автоматический деплой](#cicd-и-автоматический-деплой)
- [To do](#to-do)
- [Команда проекта](#команда-проекта)
- [Источники](#источники)

## Технологии

- **Python 3.13** & **Poetry** — язык разработки и управление зависимостями
- **Django 6.0**, **Django REST Framework** & **Gunicorn** — веб-фреймворк, REST API и WSGI-сервер
- **PostgreSQL 16** — основная реляционная база данных
- **SimpleJWT** — аутентификация и авторизация по JWT-токенам
- **Celery**, **django-celery-beat** & **Redis 7** — фоновые и периодические задачи для рассылки напоминаний
- **Nginx** — обратный прокси-сервер и раздача статических файлов
- **Docker** & **Docker Compose** — контейнеризация и оркестрация всех сервисов проекта
- **GitHub Actions** — автоматизация тестирования, линтинга и деплоя на удалённый сервер
- **Telegram Bot API** — отправка уведомлений пользователям в мессенджер
- **drf-spectacular** — автоматическая генерация документации OpenAPI (Swagger UI / ReDoc)
- **django-cors-headers** — настройка CORS для взаимодействия с фронтендом
- **Flake8**, **Black**, **Isort**, **Mypy** — контроль качества кода и статическая типизация

## Использование

После запуска проекта интерактивная документация API доступна по адресам:
- **Swagger UI:** `http://localhost/api/docs/` (или `http://<IP-сервера>/api/docs/`)
- **ReDoc:** `http://localhost/api/redoc/`
- **Админ-панель Django:** `http://localhost/admin/`

Основные эндпоинты:
- `POST /register/` — регистрация нового пользователя (с указанием `email`, `password` и `tg_chat_id`)
- `POST /login/` — получение пары JWT-токенов (`access` и `refresh`)
- `GET /habits/` — список привычек текущего пользователя (пагинация по 5 элементов)
- `GET /habits/public/` — список публичных привычек всех пользователей
- `POST /habits/create/` — создание новой привычки с валидацией бизнес-правил
- `GET /habits/<id>/`, `PATCH /habits/update/<id>/`, `DELETE /habits/delete/<id>/` — управление собственной привычкой

## Запуск через Docker Compose

Проект полностью контейнеризирован и запускается одной командой. В `docker-compose.yml` описаны 6 сервисов:
- `db` — база данных PostgreSQL 16;
- `redis` — брокер сообщений Redis 7;
- `web` — Django-приложение под управлением Gunicorn (при старте автоматически применяет миграции и собирает статику);
- `celery` — воркер для выполнения фоновых задач;
- `celery-beat` — планировщик периодических рассылок;
- `nginx` — обратный прокси на порту `80` и раздача статических файлов.

### Пошаговый запуск

1. Клонируйте репозиторий и перейдите в папку проекта:

    git clone https://github.com
    cd habit_tracker_project

2. Создайте файл `.env` на основе `.env.template` и заполните переменные окружения, указав сетевые имена сервисов Docker:

    ```
    SECRET_KEY=ваш-секретный-ключ
    DEBUG=False
    POSTGRES_DB=habit_tracker_db
    POSTGRES_USER=postgres
    POSTGRES_PASSWORD=ваш-пароль-бд
    POSTGRES_HOST=db
    POSTGRES_PORT=5432
    CELERY_BROKER_URL=redis://redis:6379/0
    CELERY_RESULT_BACKEND=redis://redis:6379/0
    TELEGRAM_BOT_TOKEN=токен-вашего-телеграм-бота
    CORS_ALLOWED_ORIGINS=http://localhost:3000
    ```

3. Соберите образы и запустите все контейнеры в фоновом режиме:

    docker compose up -d --build

4. Проверьте статус запущенных контейнеров:

    docker compose ps

## Локальная разработка без Docker

### Требования

- Python 3.13+
- Poetry
- PostgreSQL
- Redis

### Установка и запуск

1. Установите зависимости через Poetry:

    poetry install

2. Создайте файл `.env` на основе `.env.template` (в качестве хостов укажите `127.0.0.1`).

3. Примените миграции и запустите сервисы в отдельных терминалах:

    ```
    poetry run python manage.py migrate
    poetry run python manage.py runserver
    poetry run celery -A config worker -l info -P eventlet
    poetry run celery -A config beat -l info
    ```

## Тестирование и контроль качества

Проект покрыт интеграционными и модульными тестами (`APITestCase`), покрытие составляет **94%**.

Запуск тестов с отчётом о покрытии:

    poetry run coverage run --source='habits,users' --omit='*/migrations/*,*/tests.py' manage.py test
    poetry run coverage report -m

Проверка стиля кода и статической типизации:

    poetry run flake8 .
    poetry run black .
    poetry run isort .
    poetry run mypy .

## CI/CD и автоматический деплой

В файле `.github/workflows/deploy.yml` настроен пайплайн GitHub Actions, который запускается при `push` в ветки `main`, `develop`, `feature/docker-ci-cd` и при создании Pull Request:

1. **Tests** — поднимает сервисные контейнеры PostgreSQL и Redis и прогоняет тесты Django.
2. **Linters & Type Check** — проверяет код через `flake8`, `black`, `isort` и `mypy`.
3. **Build Docker Image** — проверяет сборку Docker-образа приложения.
4. **Deploy to Server** — подключается по SSH к удалённому серверу, обновляет ветку из репозитория и перезапускает сервисы командой `docker compose up -d --build`.

Для работы автодеплоя в настройках репозитория GitHub (**Settings -> Secrets and variables -> Actions**) должны быть добавлены секреты:
- `SERVER_IP` — публичный IP-адрес сервера;
- `SERVER_USER` — имя пользователя на сервере;
- `SSH_PRIVATE_KEY` — приватный SSH-ключ для доступа к серверу.

## To do

- [x] Реализовать модели пользователей и привычек
- [x] Настроить 5 бизнес-валидаторов для привычек
- [x] Реализовать пагинацию и разграничение прав доступа (свои и публичные привычки)
- [x] Подключить периодическую рассылку напоминаний в Telegram через Celery
- [x] Настроить CORS и документацию Swagger / ReDoc
- [x] Покрыть проект автотестами (94%)
- [x] Упаковать проект в Docker Compose (Django, PostgreSQL, Redis, Celery, Celery Beat, Nginx)
- [x] Настроить CI/CD и автоматический деплой на сервер через GitHub Actions

## Команда проекта

- **Keaton-F** — Back-End Python Developer ([GitHub](https://github.com))

## Источники

- Книга Джеймса Клира «Атомные привычки» (2018)
- Официальная документация [Django REST Framework](https://django-rest-framework.org), [Docker](https://docker.com) и [Telegram Bot API](https://telegram.org)
