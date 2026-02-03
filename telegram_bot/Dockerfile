"""
АКТУАЛЬНОСТЬ: Текущая разработка
МОДУЛЬ: Telegram Bot v1.0

ИСТОРИЯ ИЗМЕНЕНИЙ:
03.02.2026 - Создан Dockerfile для Telegram бота с Python 3.11
"""

# Используем slim image для уменьшения размера
FROM python:3.11-slim

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    postgresql-client \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Рабочая директория
WORKDIR /app

# Копируем requirements первыми для кэширования слоя
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код (но в dev будем использовать volume mounting)
COPY . .

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Expose порт для FastAPI (если нужен)
EXPOSE 8000

# Команда запуска (по умолчанию бот)
CMD ["python", "-m", "src.main"]
