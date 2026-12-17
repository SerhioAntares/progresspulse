#!/bin/sh
set -e

# Подготовка выполняется только в контейнере, где явно включён флаг (web).
if [ "$RUN_MIGRATIONS" = "1" ]; then
    python manage.py migrate --noinput
    python manage.py collectstatic --noinput --clear
fi

# Запускаем команду, которую передал Dockerfile (CMD) или docker-compose (command).
exec "$@"
