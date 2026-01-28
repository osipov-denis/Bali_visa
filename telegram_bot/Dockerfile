# Telegram Bot Dockerfile
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies for OCR
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-rus \
    poppler-utils \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements from all modules
COPY requirements.txt /app/
COPY telegram_bot/requirements.txt /app/telegram_bot/
COPY db/requirements.txt /app/db/
COPY services/requirements.txt /app/services/
COPY utils/requirements.txt /app/utils/

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir -r telegram_bot/requirements.txt && \
    pip install --no-cache-dir -r db/requirements.txt && \
    pip install --no-cache-dir -r services/requirements.txt

# Copy application code
COPY telegram_bot/ /app/telegram_bot/
COPY db/ /app/db/
COPY services/ /app/services/
COPY utils/ /app/utils/
COPY OCR/ /app/OCR/
COPY config/ /app/config/
COPY scheduler/ /app/scheduler/

# Create necessary directories
RUN mkdir -p /app/telegram_bot/uploads /app/telegram_bot/logs

# Create module wrappers for imports
RUN echo "from telegram_bot.config import *" > /app/config.py && \
    echo "from telegram_bot.database import *" > /app/database.py && \
    echo "from telegram_bot.handlers import *" > /app/handlers.py && \
    echo "from telegram_bot.storage import *" > /app/storage.py && \
    echo "from telegram_bot.evisa_client import *" > /app/evisa_client.py

# Run database migrations on startup
RUN cp /app/telegram_bot/entrypoint.sh /app/entrypoint.sh && \
    sed -i 's/\r$//' /app/entrypoint.sh && \
    chmod +x /app/entrypoint.sh

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD python -c "import sys; sys.exit(0)" || exit 1

# Set Python path
ENV PYTHONPATH=/app

# Run application
ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["python", "-m", "telegram_bot.bot"]
