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
- Redis 7 (кэш, сессии, брокер Celery)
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
- 📱 REST API для внешних клиентов (6 бизнес-эндпоинтов, 3 JWT-эндпоинта и healthcheck)

---

## 🏗️ Архитектура

### Схема работы приложения

```mermaid
flowchart TD
    %% Клиенты
    Client[Браузер / Мобильное приложение]

    %% Внешний слой
    Nginx[Nginx: Reverse Proxy]

    %% Бэкенд
    Gunicorn[Gunicorn: WSGI Server]
    Django[Django App + Whitenoise: статика]

    %% Внутренние сервисы Django
    DB[(PostgreSQL: Основная БД)]
    Redis[(Redis: Кэш, Сессии, Брокер)]
    Celery[Celery Worker: Фоновые задачи]
    SMTP[SMTP Mail.ru: Отправка писем]

    %% Связи
    Client -- "HTTPS / HTTP" --> Nginx
    Nginx -- "HTTP (проксирование)" --> Gunicorn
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
│   ├── middleware.py            # Кастомные middleware (RealIP, RedisStatus)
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
│
├── loadtests/                   # Нагрузочное тестирование
│   ├── locustfile.py            # Сценарий нагрузки для Locust
│   └── README.md                # Как запустить тест
│
├── docs/                        # Документация
│   └── screenshots/             # Скриншоты интерфейса для README
│
├── .github/                     # CI/CD настройки
│   └── workflows/
│       └── deploy.yml           # GitHub Actions workflow
│
├── staticfiles/                 # Собранная статика (генерируется)
├── logs/                        # Логи приложения (генерируется)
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

### Что НЕ кэшируется и почему

- **Календарь активности** — данные меняются при каждой отметке, пользователь ожидает мгновенного отображения. Кэш не даёт выигрыша в основном сценарии.
- **API списка планов** — дублирует HTML-кэш, пагинация на стороне DRF.
- **Детали плана** — сложная инвалидация (3 модели), дублирует HTML-детали.
- **Фрагменты шаблонов** — сложная инвалидация, малый выигрыш.

### Настройка

- **`CACHES`** с `RedisCache` (`django-redis`).
- **`SESSION_ENGINE`** — сессии в Redis.
- **`IGNORE_EXCEPTIONS: True`** — приложение не падает с 500-й ошибкой при недоступности Redis. Однако сессии и фоновые задачи (Celery) временно недоступны. Публичные страницы и API продолжают отвечать.
- **Graceful degradation (UX):** если Redis недоступен, на всех страницах показывается предупреждающий баннер, а страницы входа, регистрации и сброса пароля заменяются на заглушку с сообщением «Сайт временно недоступен». Это позволяет пользователю понять, что проблема временная и разработчик уже работает над ней.
- **Важно:** при недоступности Redis DRF throttling (API) и django-ratelimit (формы) не работают, так как счётчики хранятся в кэше. Это осознанный компромисс: мы жертвуем защитой от брутфорса на время сбоя, чтобы сохранить доступность сайта. При этом страницы входа, регистрации и сброса пароля блокируются заглушкой (защита от брутфорса через формы), но эндпоинт `/api/token/` остаётся доступным (JWT-аутентификация), и его throttling временно отключён.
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

**Для запуска через Docker (рекомендуется):**
- Git
- Docker с Compose v2 (Docker Desktop для Windows/macOS или Docker Engine с пакетом `docker-compose-plugin` для Linux). Проверка: `docker compose version`

**Для запуска без Docker:**
- Git
- Python 3.12+
- PostgreSQL 15+
- Redis 7+ (сессии, кэш и брокер Celery). На Windows Redis удобнее запускать через WSL2.

### Через Docker (рекомендуется)

1. **Клонируйте репозиторий**
   ```bash
   git clone https://github.com/SerhioAntares/progresspulse.git
   cd progresspulse
   ```

2. **Создайте файл переменных окружения**

   Linux / macOS / Windows PowerShell:
   ```bash
   cp .env.example .env
   ```
   Windows cmd:
   ```bat
   copy .env.example .env
   ```
   Значения по умолчанию в `.env.example` подходят для локального запуска.
   Для отправки писем (сброс пароля) укажите данные SMTP — без них остальные функции работают.

3. **Соберите и запустите контейнеры**
   ```bash
   docker compose up -d --build
   docker compose logs -f web
   ```
   Миграции и сборка статики выполняются автоматически при старте контейнера `web`.
   Дождитесь в логах строки `Listening at: http://0.0.0.0:8000` и нажмите `Ctrl+C`
   (контейнеры продолжат работу). Проверить статусы можно командой `docker compose ps`:
   `db` и `redis` должны быть `healthy`, остальные сервисы — `running`.

4. **Создайте суперпользователя**
   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

После этого проект будет доступен по адресу: `http://localhost:8000`

Остановка: `docker compose down`. Остановка с удалением данных БД: `docker compose down -v`.

### Локальный запуск (без Docker)

1. **Клонируйте репозиторий**
   ```bash
   git clone https://github.com/SerhioAntares/progresspulse.git
   cd progresspulse
   ```

2. **Создайте и активируйте виртуальное окружение**

   Linux / macOS:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
   Windows (PowerShell):
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```
   Если PowerShell запрещает запуск скриптов, выполните в этом же окне:
   `Set-ExecutionPolicy -Scope Process Bypass`

3. **Установите зависимости**
   ```bash
   pip install -r requirements.txt
   ```

4. **Подготовьте PostgreSQL и Redis**

   Подключитесь к PostgreSQL суперпользователем (`psql -U postgres`, на Linux: `sudo -u postgres psql`) и выполните:
   ```sql
   CREATE USER db_user WITH PASSWORD 'db_password' CREATEDB;
   CREATE DATABASE db_name OWNER db_user;
   ```
   Эти значения совпадают с `.env.example`. Убедитесь, что Redis запущен.

5. **Настройте переменные окружения**

   Скопируйте `.env.example` в `.env` (`cp` или `copy`) и измените две строки — при запуске без Docker сервисы доступны по `localhost`:
   ```env
   DB_HOST=localhost
   REDIS_URL=redis://localhost:6379/1
   ```
   Остальные значения оставьте без изменений.

6. **Примените миграции и создайте суперпользователя**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

7. **Запустите сервер**
   ```bash
   python manage.py runserver
   ```

   Проект будет доступен по адресу: `http://localhost:8000`

   Для фоновых задач (письма) в отдельном терминале запустите воркер Celery:
   ```bash
   celery -A progresspulse worker -l info
   ```
   На Windows добавьте `-P solo`.

---

## 🚀 Деплой

Проект развёрнут на VPS и доступен по адресу:

👉 **[https://progresspulse.ru](https://progresspulse.ru)**

Ниже — инструкция для повторного развёртывания на чистом сервере.

### Требования
- VPS с Ubuntu 22.04 или 24.04, пользователь с правами `sudo`
- Домен, у которого A-записи `your_domain.ru` и `www.your_domain.ru` указывают на IP сервера (для пробного запуска без собственного домена подойдёт адрес вида `IP-адрес.nip.io`, но Let's Encrypt может отказать в сертификате для таких общих доменов из-за лимитов)
- Открытые порты 80 и 443 (при включённом `ufw`: `sudo ufw allow 'Nginx Full'`)

### Инструкция

1. **Установите Docker и Compose v2**

   Выполните шаги из [официальной инструкции Docker для Ubuntu](https://docs.docker.com/engine/install/ubuntu/) (способ «apt repository»), затем разрешите работу без `sudo`:
   ```bash
   sudo usermod -aG docker $USER
   ```
   Выйдите из сессии и зайдите снова, затем проверьте:
   ```bash
   docker compose version
   ```

2. **Установите Nginx и Certbot**
   ```bash
   sudo apt update
   sudo apt install -y nginx certbot python3-certbot-nginx
   ```

3. **Склонируйте репозиторий и настройте окружение**
   ```bash
   cd ~
   git clone https://github.com/SerhioAntares/progresspulse.git
   cd progresspulse
   cp .env.example .env
   ```
   Сгенерируйте секретный ключ командой `openssl rand -base64 48` и измените в `.env` следующие строки:
   ```env
   SECRET_KEY=<сгенерированный ключ>
   DEBUG=False
   ALLOWED_HOSTS=your_domain.ru,www.your_domain.ru
   CSRF_TRUSTED_ORIGINS=https://your_domain.ru,https://www.your_domain.ru
   DB_PASSWORD=<надёжный пароль>
   EMAIL_HOST_PASSWORD=<пароль SMTP>
   ```

   Задайте значения `DB_NAME`, `DB_USER` и `DB_PASSWORD` до первого запуска: PostgreSQL применяет их только при создании тома с данными.

4. **Запустите проект и создайте суперпользователя**
   ```bash
   docker compose up -d --build
   docker compose logs -f web
   ```
   Миграции выполняются автоматически. Дождитесь строки `Listening at: http://0.0.0.0:8000`,
   нажмите `Ctrl+C` и выполните:
   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

5. **Настройте Nginx (сначала только HTTP)**

   Создайте файл `/etc/nginx/sites-available/progresspulse`:
   ```nginx
   server {
      listen 80;
      server_name your_domain.ru www.your_domain.ru;

      location / {
         proxy_pass http://127.0.0.1:8000;
         proxy_set_header Host $host;
         proxy_set_header X-Real-IP $remote_addr;
         proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
         proxy_set_header X-Forwarded-Proto $scheme;
      }
   }
   ```
   Включите конфигурацию и перезагрузите Nginx:
   ```bash
   sudo ln -s /etc/nginx/sites-available/progresspulse /etc/nginx/sites-enabled/progresspulse
   sudo nginx -t
   sudo systemctl reload nginx
   ```
   Статика раздаётся самим приложением через Whitenoise, отдельная настройка `location /static/` не требуется.

6. **Получите SSL-сертификат**
   ```bash
   sudo certbot --nginx --redirect -d your_domain.ru -d www.your_domain.ru
   ```
   Certbot запросит email и согласие с условиями, затем сам добавит HTTPS-блок и редирект с HTTP на HTTPS в конфигурацию Nginx.

7. **Проверьте работу**
   ```bash
   curl https://your_domain.ru/api/health/
   sudo certbot renew --dry-run
   ```

### Обновление

```bash
cd ~/progresspulse
git pull
docker compose up -d --build
```

Не используйте `docker compose down -v` на сервере: флаг `-v` удаляет данные БД.

### Резервное копирование базы данных (рекомендуется)

Подставьте `<DB_USER>` и `<DB_NAME>` из вашего `.env`.

1. **Создайте папку для бэкапов:**
   ```bash
   mkdir -p ~/backups && chmod 700 ~/backups
   ```

2. **Откройте crontab:**
   ```bash
   crontab -e
   ```

3. **Добавьте строки для ежедневного бэкапа и очистки старых:**
   Ежедневный бэкап базы данных в 3:00
   ```cron
   0 3 * * * cd $HOME/progresspulse && docker compose exec -T db pg_dump -U <DB_USER> <DB_NAME> > $HOME/backups/backup_$(date +\%Y-\%m-\%d).sql
   ```

   Удаление бэкапов старше 14 дней в 4:00
   ```cron
   0 4 * * * find $HOME/backups -name "*.sql" -mtime +14 -delete
   ```


4. **Ручной бэкап:**
   ```bash
   cd ~/progresspulse
   docker compose exec -T db pg_dump -U <DB_USER> <DB_NAME> > ~/backups/backup_$(date +%Y-%m-%d).sql
   ```

5. **Восстановление из бэкапа** (в пустую базу):
   ```bash
   cd ~/progresspulse
   docker compose stop web celery_worker
   docker compose exec -T db dropdb -U <DB_USER> <DB_NAME>
   docker compose exec -T db createdb -U <DB_USER> <DB_NAME>
   docker compose exec -T db psql -U <DB_USER> <DB_NAME> < ~/backups/backup_YYYY-MM-DD.sql
   docker compose start web celery_worker
   ```

Хранятся последние 14 дней. Восстановление проверено на практике: дамп с продакшена развёрнут на отдельном тестовом сервере, приложение поднялось и данные открылись корректно. Ограничение: копии хранятся на том же сервере, что и база. Для продакшена рекомендуется дополнительно выгружать бэкапы в S3-хранилище или на другой сервер.

---

## 📈 Нагрузочное тестирование

Проведено на отдельном тестовом VPS (Ubuntu 22.04, 2 vCPU, 2 GB RAM), развёрнутом по этой инструкции. База данных восстановлена из бэкапа продакшена. Инструмент — [Locust](https://locust.io/), нагрузка подавалась с ноутбука через интернет (задержка 20–50 мс).

Сценарий: 20 тестовых аккаунтов, JWT-аутентификация, затем GET-запросы к `/api/today/`, `/api/plans/` и `/api/activity-calendar/` с паузой 1–3 секунды. Нагрузка поднималась ступенями от 20 до 500 одновременных пользователей. Токен обновляется автоматически. Лимиты запросов на время теста отключены (`LOAD_TESTING=1`), иначе штатный лимит 5 запросов в минуту на выдачу токена не даёт провести замер. Сценарий лежит в `loadtests/locustfile.py`.

| Пользователей | Запросов/с | p95 чтения | Вход, медиана | Ошибки |
|---|---|---|---|---|
| 20 | ~10 | 230 мс | 1,2 с | 0 |
| 100 | 30–40 | 250 мс | — | 0 |
| 200 | 86 | 90 мс | 13 с | 0 |
| 500 | 221 | 90 мс | 34 с | 0,53% |

**Результат.** Чтение держит нагрузку: при 500 одновременных пользователях p95 около 90 мс и 221 запрос в секунду. PostgreSQL был загружен на 8,7%, Redis на 2,9%, соединений стабильно 9 благодаря `CONN_MAX_AGE=60`. Узкое место — выдача токена: проверка пароля это тяжёлая операция на CPU, а воркеров Gunicorn три. При 500 пользователях web занимал 92% CPU, вход растягивался до 34 секунд, и 8% запросов на вход упирались в таймаут Gunicorn.

**Что улучшить.** Увеличить число воркеров и вынести их за балансировщик, снизить стоимость хеширования пароля, защитить вход жёстким лимитом на IP, чтобы всплеск логинов не занимал все воркеры.

**Ограничения теста.** Проверялись только API-эндпоинты на чтение. HTML-страницы, POST-запросы с записью, Celery, отправка почты и статика не тестировались. Трафик шёл с одного IP.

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

### Мониторинг

Эндпоинт `/api/health/` проверяется через **UptimeRobot** (каждые 5 минут). При недоступности БД или Redis приходит уведомление на email.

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

### Пример ответа

201 Created (при повторном POST за тот же день вернётся 200 OK, так как запись обновляется).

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
- ✅ 10 API-эндпоинтов (6 бизнес + 3 JWT + healthcheck) с документацией Swagger
- ✅ Система прогрессии нагрузки и календарь активности

### Качество кода

- ✅ Код проверяется ruff и ruff-format в pre-commit
- ✅ 98 тестов, покрытие 78% (порог в CI — 75%, ниже — мёрж блокируется)
- ✅ Логирование настроено

### База данных

- ✅ Устранены N+1 запросы: чтение через `select_related` и `prefetch_related`, копирование плана через `bulk_create` (3 INSERT вместо запроса на каждый объект)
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
- ✅ Настроен `RealIPMiddleware` и `NUM_PROXIES = 1` для получения реальных IP клиентов за Nginx (корректная работа rate limiting и throttling, защита от подмены `X-Forwarded-For`).

### Инфраструктура

- ✅ Проект контейнеризирован (Docker)
- ✅ Проект задеплоен на VPS (`progresspulse.ru`)
- ✅ CI/CD настроен через GitHub Actions
- ✅ Резервное копирование БД (cron) с проверенным восстановлением
- ✅ Healthcheck-эндпоинт для мониторинга (проверяет БД и Redis)
- ✅ Настроено логирование (RotatingFileHandler: 5 MB x 3 файла)
- ✅ Ошибки 500 логируются с полным трейсбеком в файл, но не показываются пользователю
- ✅ Консольные логи включены только в режиме DEBUG
- ✅ Мониторинг доступности через UptimeRobot (уведомления при падении healthcheck)
- ✅ Нагрузочное тестирование: до 500 одновременных пользователей, 221 запрос/с, узкое место найдено и описано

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
