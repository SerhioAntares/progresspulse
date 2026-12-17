FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Непривилегированный пользователь
RUN useradd -m -u 1000 appuser

# Системные зависимости
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

# Зависимости Python (отдельным слоем для кэша сборки)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Код проекта
COPY . .

# Entrypoint: убираем возможные Windows-переводы строк и делаем исполняемым
COPY entrypoint.sh /entrypoint.sh
RUN sed -i 's/\r$//' /entrypoint.sh && chmod +x /entrypoint.sh

# Каталоги, в которые приложение пишет во время работы.
# mkdir выполняется ДО chown, иначе владельцем останется root.
RUN mkdir -p /app/logs /app/staticfiles && \
    chown -R appuser:appuser /app

USER appuser

# Переключаемся на appuser
USER appuser

EXPOSE 8000

ENTRYPOINT ["/entrypoint.sh"]
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-", "progresspulse.wsgi:application"]
