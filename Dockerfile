FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Создаём пользователя
RUN useradd -m -u 1000 appuser

# Устанавливаем системные зависимости
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

# Создаём папку для логов и даём права appuser
RUN mkdir -p /app/logs && chown -R appuser:appuser /app

# Копируем и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем проект
COPY . .

# Создаём entrypoint
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Меняем владельца всех скопированных файлов
RUN chown -R appuser:appuser /app

# Переключаемся на appuser
USER appuser

EXPOSE 8000

ENTRYPOINT ["/entrypoint.sh"]
