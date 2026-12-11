# ProgressPulse 🏋️

![CI](https://github.com/SerhioAntares/progresspulse/actions/workflows/deploy.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.12-blue)
![Django](https://img.shields.io/badge/django-6.0.3-green)
![License](https://img.shields.io/badge/license-MIT-blue)

Веб-приложение – конструктор персональных тренировок с умной прогрессией нагрузки, календарем активности и системой лайков.

## 🎯 О проекте

Приложение помогает спортсменам любого уровня структурировать свой тренировочный процесс, автоматически рассчитывать нагрузку и отслеживать динамику в удобном календаре. Основная аудитория — люди, которые тренируются самостоятельно.

---

## 🖼️ Интерфейс

Основные экраны приложения — список планов, детальный просмотр плана с прогрессией нагрузки, экран с упражнениями на сегодня и календарь активности — выглядят следующим образом:

![Список планов](docs/screenshots/plans-list.jpg)

![Детали плана](docs/screenshots/plan-detail.jpg)

![Упражнения на сегодня](docs/screenshots/today-workout.jpg)

![Календарь активности](docs/screenshots/activity-calendar.jpg)

Для удобной интеграции с внешними сервисами и мобильными клиентами в проекте реализован REST API с интерактивной документацией Swagger UI:

![Swagger UI](docs/screenshots/swagger-api.jpg)

Интерфейс полностью адаптирован под мобильные устройства. На экранах менее 1280px сайдбар скрывается, уступая место бургер-меню, а ленты с изображениями отключаются для комфортного чтения:

<div align="center">
  <img src="docs/screenshots/mobile-menu.jpg" width="300" alt="Мобильное меню">
</div>

---

## 🛠️ Технологии

### Бэкенд
- Python 3.12
- Django 6.0.3
- Django REST Framework
- PostgreSQL 15
- Redis 7 (кэш, сессии)
- Gunicorn

### Инструменты
- python-decouple (управление секретами)
- django-redis (интеграция Redis с Django)
- drf-spectacular (OpenAPI / Swagger)
- djangorestframework-simplejwt (JWT-аутентификация для API)
- Docker & Docker Compose
- Whitenoise (раздача статики)
- pre-commit (ruff, ruff-format, django-upgrade)
- pytest, pytest-django, factory_boy (тестирование)
- Celery (асинхронные задачи)

### Фронтенд
- HTML/CSS
- Bootstrap 5

---

## 🚀 Основной функционал

- 📝 Создание тренировочных планов с прогрессией нагрузки
- 📊 Автоматический расчет нагрузки упражнений для каждого дня
- 📅 Календарь активности с отметками о выполнении
- ❤️ Система лайков для публичных планов
- 📱 REST API для внешних клиентов (7 бизнес-эндпоинтов + 3 JWT-эндпоинта)

---

## 🏗️ Архитектура

### Схема работы приложения

```mermaid
flowchart TD
    %% Клиенты
    Client[Браузер / Мобильное приложение]

    %% Внешний слой
    Nginx[Nginx: Reverse Proxy & Статика]

    %% Бэкенд
    Gunicorn[Gunicorn: WSGI Server]
    Django[Django App]

    %% Внутренние сервисы Django
    DB[(PostgreSQL: Основная БД)]
    Redis[(Redis: Кэш, Сессии)]
    Celery[Celery Worker: Фоновые задачи]
    SMTP[SMTP Mail.ru: Отправка писем]

    %% Связи
    Client -- "HTTPS / HTTP" --> Nginx
    Nginx -- "HTTP (проксирование)" --> Gunicorn
    Nginx -. "Раздача /static/" .-> Client

    Gunicorn --> Django

    Django -- "SQL" --> DB
    Django -- "Чтение/Запись (кэш, сессии)" --> Redis
    Django -- "Постановка задач" --> Redis

    Redis -- "Чтение задач (брокер)" --> Celery
    Celery -- "Отправка email" --> SMTP
```

### Структура проекта

```
ProgressPulse/
├── progresspulse/               # Настройки проекта
│   ├── __init__.py
│   ├── celery.py                # Конфигурация Celery
│   ├── settings.py              # Основные настройки Django
│   ├── urls.py                  # Корневые URL-маршруты
│   ├── asgi.py                  # ASGI-конфигурация
│   └── wsgi.py                  # WSGI-конфигурация
│
├── workouts/                    # Основное приложение тренировок
│   ├── migrations/              # Миграции базы данных
│   ├── templatetags/            # Пользовательские теги шаблонов
│   ├── tests/                   # Тесты приложения
│   │   ├── conftest.py          # Общие фикстуры для pytest
│   │   ├── factories.py         # Фабрики тестовых объектов
│   │   └── test_*.py            # Файлы тестов
│   ├── __init__.py
│   ├── admin.py                 # Настройки административной панели
│   ├── apps.py                  # Конфигурация приложения
│   ├── constants.py             # Константы и вспомогательные функции
│   ├── forms.py                 # Формы для работы с данными
│   ├── models.py                # Модели (Plan, Group, Exercise, Log)
│   ├── serializers.py           # Сериализаторы DRF
│   ├── services.py              # Бизнес-логика
│   ├── signals.py               # Signals для инвалидации кэша
│   ├── tasks.py                 # Асинхронные задачи Celery
│   ├── validators.py            # Пользовательские валидаторы
│   ├── views.py                 # HTML-представления
│   ├── views_api.py             # REST API представления
│   └── api_urls.py              # URL-маршруты API
│
├── templates/                   # Общие HTML-шаблоны
├── static/                      # Общие статические файлы
│   ├── css/
│   ├── js/
│   └── images/
├── docs/                        # Документация
│   └── screenshots/             # Скриншоты интерфейса для README
│
├── .github/                     # CI/CD настройки
│   └── workflows/
│       └── deploy.yml           # GitHub Actions workflow
│
├── staticfiles/                 # Собранная статика (для продакшна)
├── logs/                        # Логи приложения
│
├── .dockerignore                # Исключения для Docker
├── .env                         # Переменные окружения (не пушится)
├── .env.example                 # Шаблон переменных окружения
├── .gitattributes               # Нормализация окончаний строк
├── .gitignore                   # Список игнорируемых файлов
├── .pre-commit-config.yaml      # Pre-commit хуки
├── Dockerfile                   # Инструкция по сборке образа
├── docker-compose.yml           # Оркестрация контейнеров
├── entrypoint.sh                # Точка входа в контейнер
├── manage.py                    # Django-скрипт управления
├── pyproject.toml               # Конфиг ruff и pytest
├── requirements.txt             # Зависимости проекта
├── LICENSE                      # Лицензия MIT
└── README.md                    # Документация проекта
```

---

## 🧠 Кэширование (Redis)

В проекте используется Redis для кэширования и хранения сессий.

### Что кэшируется

- **Сессии** — в Redis вместо БД. Быстрее, работает с несколькими воркерами.
- **Список планов пользователя (HTML)** — кэш с явной инвалидацией через Django signals (`post_save`, `post_delete`, `m2m_changed`).
- **Топ публичных планов (анонимные)** — кэш с TTL 5 минут. Для авторизованных не кэшируется (персонализация `is_user_liked`).
- **API `/api/today/`** — кэш с датой в ключе (`today:user:{id}:{date}`), TTL 1 час. Инвалидация при изменении активного плана, групп, упражнений, а также при создании или удалении лога за сегодня.
- **Graceful degradation (UX):** если Redis недоступен, на всех страницах показывается предупреждающий баннер, а страницы входа, регистрации и сброса пароля заменяются на заглушку с сообщением «Сайт временно недоступен». Это позволяет пользователю понять, что проблема временная и разработчик уже работает над ней.

### Что НЕ кэшируется и почему

- **Календарь активности** — данные меняются при каждой отметке, пользователь ожидает мгновенного отображения. Кэш не даёт выигрыша в основном сценарии.
- **API списка планов** — дублирует HTML-кэш, пагинация на стороне DRF.
- **Детали плана** — сложная инвалидация (3 модели), дублирует HTML-детали.
- **Фрагменты шаблонов** — сложная инвалидация, малый выигрыш.

### Настройка

- **`CACHES`** с `RedisCache` (`django-redis`).
- **`SESSION_ENGINE`** — сессии в Redis.
- **`IGNORE_EXCEPTIONS: True`** — приложение не падает с 500-й ошибкой при недоступности Redis. Однако сессии и фоновые задачи (Celery) временно недоступны. Публичные страницы и API продолжают отвечать.
- **Важно:** при недоступности Redis отключаются как DRF throttling (API), так и django-ratelimit (формы), так как оба используют кэш для счётчиков. Это осознанный компромисс: мы жертвуем защитой от брутфорса на время сбоя, чтобы сохранить доступность сайта для честных пользователей.
- **`KEY_PREFIX: "progresspulse"`** — все ключи с префиксом.
- **В тестах** — `LocMemCache` (не требует Redis в CI).

---

## 📧 Отправка писем (Celery)

В проекте реализована асинхронная отправка транзакционных писем (например, сброс пароля) через **Celery**.

### Как это работает

1. Пользователь запрашивает сброс пароля.
2. Django генерирует токен и передаёт задачу в очередь Redis (брокер Celery).
3. Celery-воркер забирает задачу из очереди и отправляет письмо через SMTP, не блокируя ответ пользователю.
4. При временной недоступности SMTP задача автоматически повторяется (до 3 раз с экспоненциально растущей задержкой). Таймаут в 10 секунд защищает воркер от вечного зависания.

### Почему это важно

- **Скорость:** пользователь получает ответ мгновенно, не дожидаясь ответа от SMTP-сервера (который может занимать несколько секунд).
- **Надёжность:** если сервер временно недоступен, Celery обработает ошибку, а не «уронит» страницу с 500-й ошибкой.
- **Масштабируемость:** задачи можно распределять на несколько воркеров.

### Что используется

- **Celery** в качестве асинхронного обработчика.
- **Redis** в качестве брокера и хранилища результатов.
- **SMTP** (Mail.ru) для отправки писем.

### Ограничения окружения (VPS)

Хостинг VPS (TimeWeb) по умолчанию блокирует исходящие SMTP-соединения на портах 25/465/587. Для решения проблемы была проведена диагностика (IPv4 vs IPv6), и техническая поддержка открыла порты для IP-адреса сервера. Сейчас отправка писем работает корректно.

---

## 🐳 Установка и запуск

### Требования
- Python 3.12+
- PostgreSQL 15+ (или SQLite для разработки)
- Docker (опционально)

### Через Docker (рекомендуется)

1. **Убедитесь, что Docker установлен** на вашем компьютере

2. **Клонируйте репозиторий**
   ```bash
   git clone https://github.com/SerhioAntares/progresspulse.git
   cd progresspulse
   ```

3. **Настройте переменные окружения**
   ```bash
   cp .env.example .env
   ```
   Отредактируйте `.env`, указав свои настройки.

4. **Соберите и запустите контейнеры**
   ```bash
   docker compose up -d
   ```

5. **Примените миграции**
   ```bash
   docker compose exec web python manage.py migrate
   ```

6. **Создайте суперпользователя**
   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

После этого проект будет доступен по адресу: `http://localhost:8000`

### Локальный запуск (без Docker)

1. **Клонируйте репозиторий**
   ```bash
   git clone https://github.com/SerhioAntares/progresspulse.git
   cd progresspulse
   ```

2. **Создайте и активируйте виртуальное окружение**

   **Linux / Mac:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

   **Windows:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Установите зависимости**
   ```bash
   pip install -r requirements.txt
   ```

4. **Настройте переменные окружения**
   ```bash
   cp .env.example .env
   ```
   Отредактируйте `.env`, указав свои настройки (PostgreSQL).

5. **Примените миграции**
   ```bash
   python manage.py migrate
   ```

6. **Создайте суперпользователя**
   ```bash
   python manage.py createsuperuser
   ```

7. **Запустите сервер**
   ```bash
   python manage.py runserver
   ```

После этого проект будет доступен по адресу: `http://localhost:8000`

---

## 🚀 Деплой

Проект развёрнут на VPS и доступен по адресу:

👉 **[https://progresspulse.ru](https://progresspulse.ru)**

### Требования для деплоя
- VPS с Ubuntu (или другим Linux)
- Docker & Docker Compose
- Nginx (проксирование запросов)
- Certbot (Let's Encrypt SSL)
- Домен, привязанный к IP сервера

### Инструкция по деплою (для повторного развертывания)

1. **Установите Docker и Docker Compose v2 (официальный скрипт)** на сервер
   ```bash
   curl -fsSL https://get.docker.com | sh
   ```

2. **Склонируйте репозиторий**
   ```bash
   git clone https://github.com/SerhioAntares/progresspulse.git
   cd progresspulse
   ```

3. **Настройте переменные окружения**
   ```bash
   cp .env.example .env
   ```
   Отредактируйте `.env`, указав свои настройки (PostgreSQL, домен).

4. **Запустите проект**
   ```bash
   docker compose up -d
   ```

5. **Настройте Nginx для проксирования запросов на порт 8000**

   **Пример конфигурационного Nginx: (/etc/nginx/sites-available/progresspulse)**
   ```nginx
   server {
       listen 443 ssl;
       server_name your_domain.ru www.your_domain.ru;

       ssl_certificate /etc/letsencrypt/live/your_domain.ru/fullchain.pem;
       ssl_certificate_key /etc/letsencrypt/live/your_domain.ru/privkey.pem;

       location /static/ {
           alias /root/progresspulse/staticfiles/;
           expires 30d;
       }

       location /media/ {
           alias /root/progresspulse/media/;
       }

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }

   server {
       listen 80;
       server_name your_domain.ru www.your_domain.ru;
       return 301 https://$server_name$request_uri;
   }
   ```

6. **Установите SSL-сертификат через Let's Encrypt**
   ```bash
   certbot --nginx -d your_domain.ru -d www.your_domain.ru
   ```

После этого проект будет доступен по вашему домену.

### Резервное копирование базы данных (рекомендуется)

Для защиты данных настройте автоматическое резервное копирование.

1. **Создайте папку для бэкапов:**
   ```bash
   mkdir -p /root/backups
   ```

2. **Откройте crontab:**
   ```bash
   crontab -e
   ```

3. **Добавьте строки для ежедневного бэкапа и очистки старых:**
   ```
   # Ежедневный бэкап базы данных в 3:00
   0 3 * * * cd /root/progresspulse && docker compose exec -T db pg_dump -U progresspulse_user progresspulse > /root/backups/backup_$(date +\%Y-\%m-\%d).sql

   # Удаление бэкапов старше 14 дней в 4:00
   0 4 * * * find /root/backups -name "*.sql" -mtime +14 -delete
   ```

4. **Для ручного бэкапа выполните:**
   ```bash
   cd /root/progresspulse
   docker compose exec -T db pg_dump -U progresspulse_user progresspulse > /root/backups/backup_$(date +%Y-%m-%d).sql
   ```

Бэкапы будут сохраняться в папку `/root/backups/`. Хранятся последние 14 дней.

Примечание: для продакшена рекомендуется настроить выгрузку бэкапов в S3-хранилище или на другой сервер.

---

## 📡 API

REST API реализован на Django REST Framework. Документация — Swagger UI:

- **Swagger UI:** [https://progresspulse.ru/api/docs/](https://progresspulse.ru/api/docs/)
- **OpenAPI schema:** [https://progresspulse.ru/api/schema/](https://progresspulse.ru/api/schema/)

### Эндпоинты

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| GET   | `/api/plans/`                        | Список своих планов (с пагинацией)             | Авторизованные |
| GET   | `/api/plans/{id}/`                   | Детали плана с группами и упражнениями         | Публичные — всем, приватные — владельцу |
| POST  | `/api/plans/{id}/activate/`          | Активация плана                                | Владелец плана |
| POST  | `/api/logs/`                         | Отметка тренировки на сегодня                  | Авторизованные |
| GET   | `/api/today/`                        | Упражнения на сегодня по всем активным планам  | Авторизованные |
| GET   | `/api/activity-calendar/`            | Прогресс за месяц (календарь активности)       | Авторизованные |
| POST  | `/api/token/`                        | Получение пары JWT-токенов (access + refresh)  | Все (по логину/паролю) |
| POST  | `/api/token/refresh/`                | Обновление access-токена по refresh            | Все (с валидным refresh) |
| POST  | `/api/token/verify/`                 | Проверка валидности токена                     | Все |
| GET   | `/api/health/`                       | Проверка работоспособности (БД, Redis)         | Все |

- **Мониторинг:** эндпоинт `/api/health/` проверяется через UptimeRobot (каждые 5 минут). При недоступности БД или Redis приходит уведомление на email.

### Аутентификация

Поддерживаются два способа аутентификации:

- **Session-based** (cookie) — для HTML-интерфейса. CSRF-токен обязателен для POST-запросов.
- **JWT** (Bearer-токен) — для API и мобильных клиентов. Access-токен живёт 15 минут, refresh — 7 дней. Токен передаётся в заголовке `Authorization: Bearer <access>`.

`JWTAuthentication` стоит первым в `DEFAULT_AUTHENTICATION_CLASSES`, поэтому анонимный запрос к защищённому API возвращает **401 Unauthorized** (а не 403, как при session-only).

- **Permissions**: `IsAuthenticated` для приватных эндпоинтов, `IsAuthenticatedOrReadOnly` для деталей плана.
- **Безопасность**: чужие приватные ресурсы возвращают **404** (существование не раскрывается).

### Пример запроса

```bash
# 1. Получить токены
curl -X POST https://progresspulse.ru/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "secret"}'
# → {"access": "eyJ...", "refresh": "eyJ..."}

# 2. Защищённый запрос с access-токеном
curl https://progresspulse.ru/api/plans/ \
  -H "Authorization: Bearer eyJ..."

# 3. Обновить access по refresh
curl -X POST https://progresspulse.ru/api/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh": "eyJ..."}'
# → {"access": "eyJ..."}
```

### Пример запроса (отметка тренировки)

```bash
# Токен получен выше (см. пример запроса с JWT)

# Отметить тренировку
curl -X POST https://progresspulse.ru/api/logs/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJ..." \
  -d '{"status": "done"}'
```

### Пример ответа 201 Created (при повторном POST за тот же день вернётся 200 OK, так как запись обновляется).

```json
{"id": 42, "date": "2026-10-05", "status": "done"}
```

---

## 🧪 Тестирование

Проект покрыт 98 тестами (pytest + unittest). Покрытие — 78%, CI блокирует мёрж при покрытии ниже 75%.

- Модели — `workouts/tests/test_models.py` (unittest), `workouts/tests/test_pytest_models.py` (pytest)
- Валидаторы — `workouts/tests/test_validators.py` (unittest)
- Вьюхи — `workouts/tests/test_views.py` (unittest)
- Сервисы — `workouts/tests/test_services.py` (unittest)
- REST API — `workouts/tests/test_api.py` (unittest), `workouts/tests/test_pytest_api.py` (pytest)
- Кэширование — `workouts/tests/test_pytest_services.py` (pytest)
- Задачи Celery — `workouts/tests/test_pytest_tasks.py` (pytest)
- Формы — `workouts/tests/test_pytest_forms.py` (pytest)
- Вьюхи (сброс пароля) — `workouts/tests/test_pytest_views.py` (pytest)
- JWT-аутентификация — `workouts/tests/test_pytest_api.py` (pytest)
- Rate limiting — `workouts/tests/test_pytest_api.py`, `workouts/tests/test_pytest_views.py` (pytest)

Инструменты тестирования: `pytest`, `pytest-django`, `factory_boy`.

Запуск всех тестов:

```bash
pytest
```

---

## 📋 Статус проекта

### Функционал

- ✅ MVP развёрнут в продакшене и уже используется (автор и первые пользователи).
- ✅ HTML-интерфейс и REST API реализованы
- ✅ 10 API-эндпоинтов (7 бизнес + 3 JWT) с документацией Swagger
- ✅ Система прогрессии нагрузки и календарь активности

### Качество кода

- ✅ Код проверяется ruff и ruff-format в pre-commit
- ✅ 98 тестов, покрытие 78% (порог в CI — 75%, ниже — мёрж блокируется)
- ✅ Логирование настроено

### База данных

- ✅ Устранены N+1 запросы (например, при копировании плана использован prefetch_related и select_related).
- ✅ Уникальность записей на уровне БД (`UniqueConstraint`)
- ✅ Индексы для частых запросов

### Безопасность

- ✅ CSRF-защита для сессионной аутентификации
- ✅ JWT-аутентификация для API (access 15 мин / refresh 7 дней)
- ✅ Проверка прав доступа (permissions)
- ✅ Чужие приватные ресурсы возвращают 404
- ✅ Защита от подмены id в формсетах (тест: test_cannot_edit_other_users_exercise_via_post)
- ✅ Rate limiting для API (DRF Throttle: 20/min аноним, 100/min авторизованные)
- ✅ Rate limiting для HTML-форм (django-ratelimit: логин, регистрация, сброс пароля)
- ✅ Настроен `RealIPMiddleware` для получения реальных IP клиентов за Nginx (корректная работа rate limiting и throttling)

### Инфраструктура

- ✅ Проект контейнеризирован (Docker)
- ✅ Проект задеплоен на VPS (`progresspulse.ru`)
- ✅ CI/CD настроен через GitHub Actions
- ✅ Резервное копирование БД (cron)
- ✅ Healthcheck-эндпоинт для мониторинга (проверяет БД и Redis)
- ✅ Настроено логирование (RotatingFileHandler: 5 MB x 3 файла)
- ✅ Ошибки 500 логируются с полным трейсбеком в файл, но не показываются пользователю
- ✅ Консольные логи включены только в режиме DEBUG
- ✅ Мониторинг доступности через UptimeRobot (уведомления при падении healthcheck)

### Кэширование

- ✅ Сессии в Redis
- ✅ Кэш списка планов с инвалидацией через signals
- ✅ Кэш топа для анонимных (TTL 5 мин)
- ✅ Кэш API `/api/today/` (TTL 1 час)
- ✅ Graceful degradation при недоступности Redis: публичные страницы работают, показывается предупреждающий баннер и заглушка на страницах входа/регистрации

### Асинхронность и почта

- ✅ Настроен Celery с Redis в качестве брокера
- ✅ Асинхронная отправка писем для сброса пароля
- ✅ Настроен SMTP-сервер для продакшена
- ✅ Тесты на задачи Celery и формы

---

## 👥 Контакты

- 👤 **Автор:** Антаков Сергей Алексеевич
- 📧 **Email:** [saantakov@yandex.ru](mailto:saantakov@yandex.ru)
- 💬 **Telegram:** [@sergei_antares](https://t.me/sergei_antares)

---

## 📄 Лицензия

Проект распространяется под лицензией **MIT**.
Подробнее: [LICENSE](LICENSE)
