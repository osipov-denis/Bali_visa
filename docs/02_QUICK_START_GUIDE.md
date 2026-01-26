# Quick Start Guide: Visa Assistant Bot v2.0

## 📋 Обзор Проекта

**Название:** Visa Assistant Bot v2.0 MVP
**Назначение:** Автоматизация подачи и продления виз для Индонезии через Telegram
**Архитектура:** Микросервисы (Bot + Scheduler + eVisa API + PostgreSQL + Redis)
**Стек:** Python 3.12, Telegram PTB, FastAPI, PostgreSQL, Redis, Docker
**Статус:** MVP готов к soft launch

### Ключевые Возможности

✅ **OCR паспорта** (3 движка: EasyOCR, Surya, Tesseract)
✅ **Автоматическая подача виз** (eVisa API с 2captcha)
✅ **Продление виз** в 1 клик
✅ **Групповые заявки** (2-10 человек)
✅ **Уведомления** о сроке истечения (15/7/3 дня)
✅ **Dummy ticket integration** (OnwardTicket.com)
✅ **Билингвальность** (RU/EN)

---

## 🚀 Быстрый Старт (5 минут)

### Требования

- Docker 24+ и Docker Compose 2.20+
- Git
- 4GB RAM минимум

### Шаг 1: Клонировать Репозиторий

```bash
git clone https://github.com/yourusername/Bali_visa.git
cd Bali_visa
```

### Шаг 2: Настроить Environment

```bash
# Создать .env файл из шаблона
cp .env.example .env

# Отредактировать .env (обязательные переменные)
nano .env
```

**Минимально необходимые переменные:**

```bash
# Telegram Bot
BOT_TOKEN=7890123456:AAHdqTcvCH1vGWJxfSeofSAs0K5YvSTHWrA

# PostgreSQL
DATABASE_URL=postgresql://visa_user:secure_password@postgres:5432/visa_db

# Redis
REDIS_URL=redis://:redis_password@redis:6379/0

# 2captcha (для автоматической подачи виз)
CAPTCHA_API_KEY=your_2captcha_api_key_here

# Encryption (сгенерировать: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
ENCRYPTION_KEY=your_generated_fernet_key_here
```

### Шаг 3: Запустить Все Сервисы

```bash
# Автоматический setup
./quick-start.sh

# Или вручную
docker-compose up -d
```

### Шаг 4: Проверить Работу

```bash
# Проверить статус контейнеров
docker-compose ps

# Должны быть running:
# - telegram-bot
# - scheduler
# - evisa-api
# - postgres
# - redis

# Проверить health checks
curl http://localhost:8000/health

# Ответ: {"status": "healthy", "services": {...}}
```

### Шаг 5: Тестировать Бота

1. Открыть Telegram
2. Найти бота по имени (из BOT_TOKEN)
3. Отправить `/start`
4. Следовать инструкциям

---

## 🖥️ Локальная Разработка (без Docker)

### Требования

- Python 3.12+
- PostgreSQL 16
- Redis 7
- Tesseract OCR (для OCR модуля)

### Установка Зависимостей

```bash
# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установить зависимости
pip install -r db/requirements.txt
pip install -r services/requirements.txt
pip install -r telegram_bot/requirements.txt
pip install -r evisa-api/requirements.txt
pip install -r scheduler/requirements.txt
pip install -r OCR/requirements.txt
```

### Настройка PostgreSQL

```bash
# Создать базу данных
createdb visa_db

# Применить миграции
cd db
alembic upgrade head
```

### Запуск Сервисов

**Terminal 1: PostgreSQL & Redis**
```bash
# Через Docker (рекомендуется)
docker-compose up postgres redis
```

**Terminal 2: Telegram Bot**
```bash
cd telegram_bot
export DATABASE_URL=postgresql://localhost:5432/visa_db
export REDIS_URL=redis://localhost:6379/0
export BOT_TOKEN=your_bot_token

python bot.py
```

**Terminal 3: Scheduler**
```bash
cd scheduler
python -m scheduler.cron_scheduler
```

**Terminal 4: eVisa API**
```bash
cd evisa-api
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🌐 Деплой на Сервер (Production)

### Вариант 1: VPS/Dedicated Server (Рекомендуется)

#### Требования
- Ubuntu 22.04 LTS
- 2+ CPU cores
- 4GB+ RAM
- 40GB+ SSD
- Открытые порты: 22 (SSH), 80 (HTTP), 443 (HTTPS)

#### Шаг 1: Подготовить Сервер

```bash
# SSH в сервер
ssh root@your-server-ip

# Обновить систему
apt update && apt upgrade -y

# Установить Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Установить Docker Compose
apt install docker-compose-plugin -y

# Создать пользователя для приложения
adduser visa-bot
usermod -aG docker visa-bot
su - visa-bot
```

#### Шаг 2: Склонировать Репозиторий

```bash
git clone https://github.com/yourusername/Bali_visa.git
cd Bali_visa
```

#### Шаг 3: Настроить Production Environment

```bash
# Создать production .env
cp .env.example .env
nano .env

# Изменить на production значения:
# - Strong passwords для PostgreSQL и Redis
# - Production DATABASE_URL
# - Real API keys (2captcha, bot token)
# - ENCRYPTION_KEY (новый ключ для production!)
```

#### Шаг 4: Настроить SSL (Let's Encrypt)

```bash
# Установить certbot
apt install certbot python3-certbot-nginx -y

# Получить SSL сертификат
certbot --nginx -d yourdomain.com -d api.yourdomain.com

# Автоматическое обновление
systemctl enable certbot.timer
```

#### Шаг 5: Запустить Production

```bash
# Запустить все сервисы
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Проверить логи
docker-compose logs -f --tail=100

# Проверить health
curl https://api.yourdomain.com/health
```

#### Шаг 6: Настроить Автозапуск

```bash
# Создать systemd service
sudo nano /etc/systemd/system/visa-bot.service
```

```ini
[Unit]
Description=Visa Assistant Bot
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/visa-bot/Bali_visa
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
User=visa-bot

[Install]
WantedBy=multi-user.target
```

```bash
# Включить автозапуск
sudo systemctl enable visa-bot
sudo systemctl start visa-bot
```

---

### Вариант 2: GitHub Actions CI/CD (Автодеплой)

#### Настроить GitHub Secrets

В репозитории GitHub → Settings → Secrets and variables → Actions:

```
SERVER_HOST=your-server-ip
SERVER_USER=visa-bot
SERVER_SSH_KEY=<содержимое ~/.ssh/id_rsa>
DOCKER_USERNAME=your-dockerhub-username
DOCKER_PASSWORD=your-dockerhub-token
BOT_TOKEN=your-telegram-bot-token
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
CAPTCHA_API_KEY=your-2captcha-key
ENCRYPTION_KEY=your-fernet-key
```

#### Деплой

```bash
# Просто пушим в main ветку
git add .
git commit -m "feat: new feature"
git push origin main

# GitHub Actions автоматически:
# 1. Прогонит тесты
# 2. Соберет Docker images
# 3. Задеплоит на сервер
# 4. Отправит уведомление в Telegram
```

---

## 🔧 Основные Конфигурации

### Bot Configuration (telegram_bot/config.py)

```python
# Telegram Bot
BOT_TOKEN: str  # Токен от @BotFather

# Database
DATABASE_URL: str  # PostgreSQL connection string

# Redis
REDIS_URL: str  # Redis connection string

# eVisa API
EVISA_API_URL: str = "http://evisa-api:8000"  # Internal service URL
EVISA_API_TIMEOUT: int = 300  # 5 minutes
EVISA_API_MAX_RETRIES: int = 2

# OCR Settings
OCR_ENGINES: list = ["easyocr", "surya", "tesseract"]
OCR_CONFIDENCE_THRESHOLD: float = 0.70

# Scheduler
SCHEDULER_ENABLED: bool = True
SCHEDULER_CRON_HOUR: int = 9  # 9:00 AM UTC
SCHEDULER_TIMEZONE: str = "UTC"
```

### eVisa API Configuration (evisa-api/main.py)

```python
# 2captcha Settings
CAPTCHA_API_KEY: str  # From 2captcha.com
CAPTCHA_TIMEOUT: int = 60  # seconds

# Playwright Browser
BROWSER_HEADLESS: bool = True
BROWSER_TIMEOUT: int = 30000  # 30 seconds

# Email Service (mail.tm)
EMAIL_SERVICE_URL: str = "https://api.mail.tm"
```

### Database Migrations

```bash
# Создать новую миграцию
cd db
alembic revision -m "add new field to users"

# Применить миграции
alembic upgrade head

# Откатить миграцию
alembic downgrade -1

# Посмотреть текущую версию
alembic current
```

---

## 📊 Мониторинг и Логи

### Просмотр Логов

```bash
# Все сервисы
docker-compose logs -f

# Только bot
docker-compose logs -f telegram-bot

# Только scheduler
docker-compose logs -f scheduler

# Последние 100 строк
docker-compose logs --tail=100 telegram-bot
```

### Health Checks

```bash
# eVisa API
curl http://localhost:8000/health

# PostgreSQL
docker-compose exec postgres pg_isready

# Redis
docker-compose exec redis redis-cli ping
```

### Метрики (Prometheus)

```bash
# OCR метрики
curl http://localhost:8001/metrics | grep ocr_

# Scheduler метрики
curl http://localhost:8002/metrics | grep scheduler_
```

---

## 🛠️ Troubleshooting

### Проблема: Bot не запускается

**Симптом:** `telegram-bot` контейнер постоянно рестартится

**Решение:**
```bash
# Проверить логи
docker-compose logs telegram-bot

# Частые причины:
# 1. Неверный BOT_TOKEN
echo $BOT_TOKEN  # Проверить токен

# 2. PostgreSQL недоступен
docker-compose exec telegram-bot ping postgres

# 3. Миграции не применены
docker-compose exec telegram-bot alembic current
```

---

### Проблема: OCR не работает

**Симптом:** Ошибка "Failed to process passport"

**Решение:**
```bash
# Проверить установку Tesseract
docker-compose exec telegram-bot tesseract --version

# Проверить доступность Redis
docker-compose exec telegram-bot redis-cli -h redis ping

# Проверить логи OCR
docker-compose logs telegram-bot | grep OCR
```

---

### Проблема: eVisa API таймаут

**Симптом:** Submission таймаутит через 5 минут

**Решение:**
```bash
# Увеличить таймаут в .env
EVISA_API_TIMEOUT=600  # 10 minutes

# Перезапустить
docker-compose restart telegram-bot evisa-api

# Проверить 2captcha баланс
curl https://2captcha.com/res.php?key=YOUR_KEY&action=getbalance
```

---

## 🔐 Безопасность

### Checklist

- [ ] Сгенерирован уникальный `ENCRYPTION_KEY` для production
- [ ] Используются сильные пароли для PostgreSQL и Redis
- [ ] SSL сертификат установлен (HTTPS)
- [ ] Firewall настроен (только 22, 80, 443 открыты)
- [ ] SSH доступ только по ключу (отключен password auth)
- [ ] `.env` файл добавлен в `.gitignore`
- [ ] Регулярные бэкапы PostgreSQL настроены
- [ ] Dependabot включен для security updates

### Создание Бэкапов

```bash
# Автоматический бэкап PostgreSQL
docker-compose exec postgres pg_dump -U visa_user visa_db > backup_$(date +%Y%m%d).sql

# Настроить cron для ежедневных бэкапов
crontab -e
# Добавить:
0 2 * * * cd /home/visa-bot/Bali_visa && docker-compose exec -T postgres pg_dump -U visa_user visa_db | gzip > backups/db_$(date +\%Y\%m\%d).sql.gz
```

---

## 📚 Дополнительная Документация

- **Архитектура:** См. `docs/03_ARCHITECTURE.md`
- **API Reference:** См. `evisa-api/README.md`, `services/README.md`
- **Разработка:** См. `docs/01_DEVELOPMENT_ANALYSIS.md`
- **Тестирование:** См. `tests/README.md`
- **Deployment:** См. `DEPLOYMENT.md`

---

## 🆘 Поддержка

**Документация:** `docs/` folder
**Issues:** GitHub Issues
**Telegram Support:** @your_support_bot
**Email:** support@yourdomain.com

**Время ответа:** 24 часа в рабочие дни
