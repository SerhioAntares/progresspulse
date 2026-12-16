#!/bin/sh

# Если это celery_worker (по hostname или переменной), не делаем миграции
if [ "$HOSTNAME" = "progresspulse_celery" ]; then
    exec celery -A progresspulse worker --loglevel=info
fi

# Применяем миграции
python manage.py migrate --noinput

# Собираем статику
python manage.py collectstatic --noinput --clear

exec gunicorn --bind 0.0.0.0:8000 progresspulse.wsgi:application
