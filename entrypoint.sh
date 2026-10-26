#!/bin/sh

# Применяем миграции
python manage.py migrate --noinput

# Собираем статику (теперь внутри контейнера, с доступом к .env)
python manage.py collectstatic --noinput --clear

# Запускаем Gunicorn
exec gunicorn --bind 0.0.0.0:8000 progresspulse.wsgi:application
