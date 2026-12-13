#!/bin/sh

# Создаём папки (от root)
mkdir -p /app/logs /app/staticfiles
chown -R appuser:appuser /app/logs /app/staticfiles

# Применяем миграции
python manage.py migrate --noinput

# Собираем статику
python manage.py collectstatic --noinput --clear

# Переключаемся на appuser и запускаем
if [ $# -eq 0 ]; then
    exec gosu appuser gunicorn --bind 0.0.0.0:8000 progresspulse.wsgi:application
else
    exec gosu appuser "$@"
fi
