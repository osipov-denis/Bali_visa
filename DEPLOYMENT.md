# Deployment Guide - Visa Assistant Bot

**Version:** 2.0
**Last Updated:** 2026-01-26
**Status:** Production Ready

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [Configuration](#configuration)
4. [Deployment Steps](#deployment-steps)
5. [Health Checks](#health-checks)
6. [Monitoring](#monitoring)
7. [Troubleshooting](#troubleshooting)
8. [Maintenance](#maintenance)
9. [Security](#security)

---

## Prerequisites

### System Requirements

**Minimum:**
- CPU: 2 cores
- RAM: 4 GB
- Storage: 20 GB SSD
- OS: Ubuntu 20.04+ / Debian 11+ / CentOS 8+

**Recommended (Production):**
- CPU: 4 cores
- RAM: 8 GB
- Storage: 50 GB SSD
- OS: Ubuntu 22.04 LTS

### Software Requirements

1. **Docker** (v24.0+)
   ```bash
   curl -fsSL https://get.docker.com | sh
   sudo usermod -aG docker $USER
   ```

2. **Docker Compose** (v2.20+)
   ```bash
   sudo apt-get update
   sudo apt-get install docker-compose-plugin
   ```

3. **Git**
   ```bash
   sudo apt-get install git
   ```

### API Keys & Tokens

Before deployment, obtain:

1. **Telegram Bot Token**
   - Message [@BotFather](https://t.me/BotFather) on Telegram
   - Use `/newbot` command
   - Save token securely

2. **2captcha API Key** (optional for auto-CAPTCHA solving)
   - Register at [2captcha.com](https://2captcha.com)
   - Top up balance ($5 minimum)
   - Copy API key from dashboard

3. **Encryption Key** (for password storage)
   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

---

## Quick Start

### 1. Clone Repository

```bash
cd /opt
sudo git clone https://github.com/yourusername/visa-bot.git
cd visa-bot
```

### 2. Configure Environment

```bash
cp .env.example .env
nano .env
```

Fill in required values:
```env
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
POSTGRES_PASSWORD=your_secure_password_here
REDIS_PASSWORD=your_redis_password_here
ENCRYPTION_KEY=your_fernet_key_here
CAPTCHA_API_KEY=your_2captcha_key_here
```

### 3. Start Services

```bash
docker-compose up -d
```

### 4. Verify Deployment

```bash
docker-compose ps
docker-compose logs -f telegram-bot
```

Expected output:
```
✅ All services running
✅ PostgreSQL ready
✅ Redis connected
✅ Telegram bot started
✅ Scheduler initialized
```

---

## Configuration

### Environment Variables

See [`.env.example`](.env.example) for full list.

**Critical Variables:**

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `TELEGRAM_BOT_TOKEN` | ✅ Yes | Telegram bot token | `123456:ABC-DEF...` |
| `POSTGRES_PASSWORD` | ✅ Yes | Database password | `MySecurePass123!` |
| `REDIS_PASSWORD` | ✅ Yes | Redis password | `RedisSecure456!` |
| `ENCRYPTION_KEY` | ✅ Yes | Fernet encryption key | `gAAAAAB...` |
| `CAPTCHA_API_KEY` | ⚠️ Optional | 2captcha API key | `a1b2c3d4...` |
| `LOG_LEVEL` | ❌ No | Logging verbosity | `INFO` (default) |

### Service Ports

Default ports (configurable in `.env`):

| Service | Port | Internal | External |
|---------|------|----------|----------|
| PostgreSQL | 5432 | ✅ | ❌ |
| Redis | 6379 | ✅ | ❌ |
| eVisa API | 8000 | ✅ | ❌ |
| Telegram Bot | - | ✅ | ✅ (Telegram) |
| Scheduler | - | ✅ | ❌ |

**Note:** Only Telegram bot communicates externally. All other services are internal.

---

## Deployment Steps

### Development Environment

```bash
# 1. Clone and configure
git clone <repo-url>
cd visa-bot
cp .env.example .env.dev
nano .env.dev

# 2. Start services
docker-compose --env-file .env.dev up

# 3. Watch logs
docker-compose logs -f
```

### Staging Environment

```bash
# 1. Create staging env
cp .env.example .env.staging
nano .env.staging

# 2. Start with staging config
docker-compose --env-file .env.staging up -d

# 3. Run database migrations
docker-compose exec telegram-bot alembic upgrade head

# 4. Test with test users
# Send /start to bot on Telegram
```

### Production Environment

```bash
# 1. Configure production environment
cp .env.example .env
nano .env

# 2. Build images
docker-compose build --no-cache

# 3. Start services
docker-compose up -d

# 4. Check health
./scripts/health-check.sh

# 5. Monitor logs
docker-compose logs -f --tail=100

# 6. Set up daily backups
crontab -e
# Add: 0 3 * * * /opt/visa-bot/scripts/backup.sh
```

---

## Health Checks

### Service Health

```bash
# Check all services
docker-compose ps

# Check specific service
docker-compose exec postgres pg_isready
docker-compose exec redis redis-cli ping
docker-compose exec evisa-api curl http://localhost:8000/health
```

### Database Health

```bash
# Check PostgreSQL connection
docker-compose exec postgres psql -U visabot -c "SELECT 1"

# Check database size
docker-compose exec postgres psql -U visabot -c "SELECT pg_size_pretty(pg_database_size('visabot'))"

# Check table counts
docker-compose exec postgres psql -U visabot -c "
  SELECT tablename, n_live_tup AS row_count
  FROM pg_stat_user_tables
  ORDER BY n_live_tup DESC
"
```

### Redis Health

```bash
# Check Redis connection
docker-compose exec redis redis-cli --raw incr ping

# Check cache stats
docker-compose exec redis redis-cli info stats

# Check memory usage
docker-compose exec redis redis-cli info memory
```

### Application Health

```bash
# Check eVisa API
curl http://localhost:8000/health/ready

# Check Telegram bot logs
docker-compose logs telegram-bot --tail 50

# Check scheduler logs
docker-compose logs scheduler --tail 50
```

---

## Monitoring

### Log Management

**View logs:**
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f telegram-bot

# Last 100 lines
docker-compose logs --tail=100 evisa-api

# Since timestamp
docker-compose logs --since="2024-01-26T10:00:00"
```

**Log rotation:**

Create `/etc/logrotate.d/visa-bot`:
```
/opt/visa-bot/telegram_bot/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 root root
    sharedscripts
    postrotate
        docker-compose restart telegram-bot
    endscript
}
```

### Resource Monitoring

```bash
# Container stats
docker stats

# Disk usage
docker system df

# Volume usage
docker volume ls
du -sh /var/lib/docker/volumes/visa-bot_postgres_data
```

### Database Monitoring

```bash
# Active connections
docker-compose exec postgres psql -U visabot -c "
  SELECT count(*) FROM pg_stat_activity
  WHERE state = 'active'
"

# Slow queries
docker-compose exec postgres psql -U visabot -c "
  SELECT pid, now() - pg_stat_activity.query_start AS duration, query
  FROM pg_stat_activity
  WHERE state = 'active' AND (now() - pg_stat_activity.query_start) > interval '5 seconds'
"
```

---

## Troubleshooting

### Common Issues

#### 1. Bot not starting

**Symptom:** `telegram-bot` container exits immediately

**Solutions:**
```bash
# Check logs
docker-compose logs telegram-bot

# Common causes:
# - Invalid TELEGRAM_BOT_TOKEN
# - Database connection failed
# - Missing ENCRYPTION_KEY

# Fix: Update .env and restart
docker-compose restart telegram-bot
```

#### 2. Database connection errors

**Symptom:** `could not connect to server: Connection refused`

**Solutions:**
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check PostgreSQL logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres

# Wait for health check
docker-compose exec postgres pg_isready
```

#### 3. OCR not working

**Symptom:** Passport scanning fails or hangs

**Solutions:**
```bash
# Check Tesseract installation
docker-compose exec telegram-bot tesseract --version

# Check logs for OCR errors
docker-compose logs telegram-bot | grep OCR

# Restart bot to clear cache
docker-compose restart telegram-bot
```

#### 4. Scheduler not sending notifications

**Symptom:** No notifications at scheduled time

**Solutions:**
```bash
# Check scheduler logs
docker-compose logs scheduler

# Verify scheduler is running
docker-compose ps scheduler

# Manually trigger monitoring
docker-compose exec telegram-bot python -c "
from telegram_bot.handlers import testnotify_command
# Test notification
"
```

### Complete Reset

**⚠️ WARNING: This deletes all data!**

```bash
# Stop all services
docker-compose down

# Remove volumes (deletes database)
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Clean everything
docker system prune -a --volumes

# Rebuild from scratch
docker-compose up -d --build
```

---

## Maintenance

### Database Backups

**Manual backup:**
```bash
# Backup to file
docker-compose exec postgres pg_dump -U visabot visabot > backup_$(date +%Y%m%d_%H%M%S).sql

# Compress backup
gzip backup_*.sql
```

**Automated daily backups:**

Create `/opt/visa-bot/scripts/backup.sh`:
```bash
#!/bin/bash
BACKUP_DIR="/opt/visa-bot/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
docker-compose exec -T postgres pg_dump -U visabot visabot | gzip > $BACKUP_DIR/backup_$DATE.sql.gz

# Keep last 30 days
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +30 -delete

echo "Backup completed: backup_$DATE.sql.gz"
```

Add to crontab:
```bash
chmod +x /opt/visa-bot/scripts/backup.sh
crontab -e
# Add: 0 3 * * * /opt/visa-bot/scripts/backup.sh
```

**Restore from backup:**
```bash
# Restore from backup
gunzip < backup_20260126_030000.sql.gz | docker-compose exec -T postgres psql -U visabot visabot
```

### Updates & Upgrades

**Update application:**
```bash
# Pull latest code
git pull

# Rebuild images
docker-compose build --no-cache

# Restart services
docker-compose up -d

# Run migrations
docker-compose exec telegram-bot alembic upgrade head
```

**Update Docker images:**
```bash
# Pull latest base images
docker-compose pull

# Rebuild and restart
docker-compose up -d --build
```

### Database Migrations

```bash
# Check current version
docker-compose exec telegram-bot alembic current

# View migration history
docker-compose exec telegram-bot alembic history

# Upgrade to latest
docker-compose exec telegram-bot alembic upgrade head

# Rollback one version
docker-compose exec telegram-bot alembic downgrade -1
```

---

## Security

### Security Checklist

- [ ] Strong passwords in `.env` (20+ characters)
- [ ] `.env` file not committed to Git
- [ ] Firewall configured (allow only necessary ports)
- [ ] PostgreSQL not exposed externally
- [ ] Redis password protected
- [ ] Daily backups enabled
- [ ] Log rotation configured
- [ ] Regular updates scheduled
- [ ] SSL/TLS for external connections

### Firewall Configuration

```bash
# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS (if using nginx)
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Block all other external access
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Enable firewall
sudo ufw enable
```

### Secret Rotation

**Rotate encryption key:**
```bash
# 1. Generate new key
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# 2. Update .env
nano .env

# 3. Restart bot
docker-compose restart telegram-bot

# ⚠️ Note: Old passwords cannot be decrypted with new key
# Re-encrypt existing passwords if needed
```

---

## Production Checklist

Before launching to production:

- [ ] All environment variables configured
- [ ] Database backups automated
- [ ] Health checks passing
- [ ] Logs reviewed for errors
- [ ] Resource limits set (CPU/memory)
- [ ] Monitoring configured
- [ ] Firewall rules applied
- [ ] SSL certificates installed (if using nginx)
- [ ] Test users verified bot works end-to-end
- [ ] Rollback plan documented
- [ ] Support contact configured
- [ ] Documentation updated

---

## Support

**Issues:** https://github.com/yourusername/visa-bot/issues
**Documentation:** https://github.com/yourusername/visa-bot/wiki
**Email:** support@yourdomain.com

---

**Last Updated:** 2026-01-26
**Maintained By:** Claude Agent
