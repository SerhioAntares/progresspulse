#!/bin/sh

# Применяем миграции
python manage.py migrate --noinput

# Собираем статику
python manage.py collectstatic --noinput --clear

# Запускаем то, что передали в command (или gunicorn по умолчанию)
if [ $# -eq 0 ]; then
    exec gunicorn --bind 0.0.0.0:8000 progresspulse.wsgi:application
else
    exec "$@"
fi
