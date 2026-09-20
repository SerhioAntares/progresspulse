# ProgressPulse 🏋️

Веб-приложение – конструктор персональных тренировок с умной прогрессией нагрузки, календарем активности и системой лайков.

## 🎯 О проекте

Приложение помогает спортсменам любого уровня структурировать свой тренировочный процесс, автоматически рассчитывать нагрузку и отслеживать динамику в удобном календаре. Основная аудитория — люди, которые тренируются самостоятельно.

## 🛠️ Технологии

### Бэкенд
- Python 3.12
- Django 6.0.3
- PostgreSQL 18
- Gunicorn

### Инструменты
- python-decouple (управление секретами)
- drf-spectacular (документация API)
- Docker & Docker Compose

### Фронтенд
- HTML/CSS
- Bootstrap 5

## 🚀 Основной функционал

- 📝 Создание тренировочных планов с прогрессией нагрузки
- 📊 Автоматический расчет нагрузки упражнений для каждого дня
- 📅 Календарь активности с отметками о выполнении
- ❤️ Система лайков для публичных планов

## 🏗️ Архитектура

```
ProgressPulse/
├── progresspulse/               # Настройки проекта
│   ├── __init__.py
│   ├── settings.py              # Основные настройки Django
│   ├── urls.py                  # Корневые URL-маршруты
│   ├── asgi.py                  # ASGI-конфигурация
│   └── wsgi.py                  # WSGI-конфигурация
│
├── workouts/                    # Основное приложение тренировок
│   ├── migrations/              # Миграции базы данных
│   ├── templatetags/            # Пользовательские теги шаблонов
│   ├── __init__.py
│   ├── admin.py                 # Настройки административной панели
│   ├── apps.py                  # Конфигурация приложения
│   ├── constants.py             # Константы и вспомогательные функции
│   ├── forms.py                 # Формы для работы с данными
│   ├── models.py                # Модели (Plan, Group, Exercise, Log)
│   ├── tests/                   # Тесты приложения
│   ├── validators.py            # Пользовательские валидаторы
│   └── views.py                 # Представления
│
├── templates/                   # Общие HTML-шаблоны
├── static/                      # Общие статические файлы
│   ├── css/
│   ├── js/
│   └── images/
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
├── .gitignore                   # Список игнорируемых файлов
├── Dockerfile                   # Инструкция по сборке образа
├── docker-compose.yml           # Оркестрация контейнеров
├── entrypoint.sh                # Точка входа в контейнер
├── manage.py                    # Django-скрипт управления
├── Procfile                     # Конфигурация для деплоя (PythonAnywhere)
├── requirements.txt             # Зависимости проекта
├── LICENSE                      # Лицензия MIT
└── README.md                    # Документация проекта
```
## 🐳 Установка и запуск

### Требования
- Python 3.12+
- PostgreSQL 18+ (или SQLite для разработки)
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
   docker-compose up -d
   ```

5. **Примените миграции**
   ```bash
   docker-compose exec web python manage.py migrate
   ```

6. **Создайте суперпользователя**
   ```bash
   docker-compose exec web python manage.py createsuperuser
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

## 🚀 Деплой

Проект развёрнут на VPS и доступен по адресу:

👉 **[https://progresspulse.ru](https://progresspulse.ru)**

### Требования для деплоя
- Docker & Docker Compose
- Домен (привязан к IP сервера)

### Инструкция по деплою (для повторного развертывания)

1. **Установите Docker и Docker Compose** на сервер
   ```bash
   sudo apt update && sudo apt install docker.io docker-compose -y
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
   docker-compose up -d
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
   0 3 * * * cd /root/progresspulse && docker-compose exec -T web python manage.py dumpdata > /root/backups/backup_$(date +\%Y-\%m-\%d).json

   # Удаление бэкапов старше 14 дней в 4:00
   0 4 * * * find /root/backups -name "*.json" -mtime +14 -delete
   ```

4. **Для ручного бэкапа выполните:**
   ```bash
   cd /root/progresspulse
   docker-compose exec -T web python manage.py dumpdata > /root/backups/backup_$(date +%Y-%m-%d).json
   ```

Бэкапы будут сохраняться в папку `/root/backups/`. Хранятся последние 14 дней.

## 🧪 Тестирование

Проект покрыт тестами для моделей, представлений и валидаторов. Для запуска всех тестов выполните следующую команду:

```bash
python manage.py test
```

## 📖 API Документация

После запуска проекта документация API доступна по адресу:

- **Swagger UI:** `/api/docs/`
- **OpenAPI схема:** `/api/schema/`


## 📋 Статус проекта

✅ Проект полностью готов к использованию  
✅ Функционал реализован и протестирован  
✅ Код соответствует PEP8  
✅ Тесты написаны (35 тестов)  
✅ Логирование настроено  
✅ Документация API настроена (Swagger)  
✅ Проект контейнеризирован (Docker)  
✅ Проект задеплоен на VPS (`progresspulse.ru`)  
✅ CI/CD настроен через GitHub Actions
✅ Оптимизированы запросы к БД (устранены N+1)

## 👥 Контакты

👤 **Автор:** Антаков Сергей Алексеевич  
📧 **Email:** [saantakov@yandex.ru](mailto:saantakov@yandex.ru)  
💬 **Telegram:** [@sergei_antares](https://t.me/sergei_antares)

## 📄 Лицензия

Проект распространяется под лицензией **MIT**.  
Подробнее: [LICENSE](LICENSE)
