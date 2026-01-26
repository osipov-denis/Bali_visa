# Scheduler Service Dockerfile
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt /app/
COPY scheduler/requirements.txt /app/scheduler/
COPY db/requirements.txt /app/db/

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir -r scheduler/requirements.txt && \
    pip install --no-cache-dir -r db/requirements.txt && \
    pip install --no-cache-dir python-telegram-bot==21.0

# Copy application code
COPY scheduler/ /app/scheduler/
COPY db/ /app/db/
COPY utils/ /app/utils/

# Create logs directory
RUN mkdir -p /app/scheduler/logs

# Set Python path
ENV PYTHONPATH=/app

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD python -c "import sys; sys.exit(0)" || exit 1

# Run scheduler
CMD ["python", "-m", "scheduler.cron_scheduler"]
