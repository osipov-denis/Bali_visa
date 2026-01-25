# Visa Monitoring Scheduler Service

Automated service for monitoring visa expiry dates and sending proactive notifications to users.

## Overview

The Visa Monitoring Scheduler is a core component of the Visa Assistant Bot that provides:

- **Daily automated monitoring** of all active visas
- **Proactive notifications** at 15, 7, and 3 days before expiry
- **Automatic status updates** (active → expiring → expired)
- **Duplicate prevention** - notifications sent only once per threshold
- **Robust error handling** with comprehensive logging
- **Manual job triggering** for testing and on-demand checks

## Architecture

### Components

1. **VisaMonitor** (`visa_monitor.py`)
   - Core monitoring logic
   - Database queries for active visas
   - Notification creation and delivery
   - Status update automation

2. **VisaMonitoringScheduler** (`cron_scheduler.py`)
   - APScheduler-based cron job manager
   - Daily execution at configurable time
   - Graceful shutdown handling
   - Job execution logging

### Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    Daily Cron Job (9:00 AM UTC)             │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  1. Query all active/expiring visas from database           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  2. For each visa:                                          │
│     - Calculate days_remaining                              │
│     - Update visa.days_remaining in DB                      │
│     - Determine status (active/expiring/expired)            │
│     - Update visa.status if changed                         │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  3. Check notification thresholds (15, 7, 3 days):          │
│     - Check if notification already sent                    │
│     - Create notification message                           │
│     - Send via Telegram bot                                 │
│     - Save to notifications table                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│  4. Log statistics and errors                               │
└─────────────────────────────────────────────────────────────┘
```

## Installation

### 1. Install Dependencies

```bash
cd scheduler
pip install -r requirements.txt
```

### 2. Database Setup

Ensure PostgreSQL database is configured and migrations are applied:

```bash
cd ..
alembic upgrade head
```

### 3. Configuration

The scheduler uses the following default settings:

- **Execution time**: 9:00 AM UTC daily
- **Notification thresholds**: 15, 7, 3 days before expiry
- **Timezone**: UTC (configurable)

## Usage

### Running as a Standalone Service

```bash
# From project root
python -m scheduler.cron_scheduler
```

This will:
1. Start the scheduler
2. Run daily monitoring job at 9:00 AM UTC
3. Continue running until interrupted (Ctrl+C or SIGTERM)

### Running with Telegram Bot Integration

```python
from telegram.ext import Application
from scheduler.cron_scheduler import VisaMonitoringScheduler

# Initialize Telegram bot
bot_app = Application.builder().token("YOUR_BOT_TOKEN").build()

# Initialize scheduler with bot
scheduler = VisaMonitoringScheduler(
    telegram_bot=bot_app.bot,
    cron_hour=9,
    cron_minute=0,
    timezone='UTC'
)

# Start scheduler
scheduler.start()

# Run forever
await scheduler.run_forever()
```

### Manual Job Triggering

```python
from scheduler.cron_scheduler import VisaMonitoringScheduler

scheduler = VisaMonitoringScheduler()
scheduler.start()

# Trigger job immediately for testing
stats = await scheduler.run_job_now()

print(f"Checked: {stats['visas_checked']}")
print(f"Notifications sent: {stats['notifications_sent']}")
```

### Direct Monitoring (Without Scheduler)

```python
from scheduler.visa_monitor import monitor_visas_job

# Run monitoring job once
stats = await monitor_visas_job(bot=None)
```

## Notification System

### Notification Thresholds

The system sends notifications at the following intervals:

| Days Before Expiry | Urgency | Emoji | Action Required |
|-------------------|---------|-------|-----------------|
| 15 days | Medium | ⚠️ | Start planning extension |
| 7 days | High | ⚠️⚠️ | Urgently extend or book flight |
| 3 days | Critical | 🚨 | Immediate action required |

### Notification Message Format

```markdown
⚠️ *Visa Expiration Alert* ⚠️

Your visa for *Indonesia* is expiring soon!

📅 Expiry Date: 2026-02-15
⏰ Days Remaining: *7 days*
📊 Status: EXPIRING

🔄 *Action Required:* Extend your visa or leave the country to avoid overstay penalties.

💰 Overstay penalties in Indonesia:
• $35 per day
• Risk of deportation
• Future visa bans

✅ *What you can do:*
• Use /extend to extend your visa (one-click!)
• Use /status to check all your visas
• Contact us: /help

Stay safe and avoid penalties! 🛡️
```

### Duplicate Prevention

- Each notification type (e.g., `expiry_warning_15d`) is sent **only once** per visa
- System checks `notifications` table before sending
- If notification already exists, it's skipped

## Visa Status Management

The scheduler automatically updates visa statuses based on days remaining:

| Days Remaining | Status | Description |
|---------------|--------|-------------|
| > 15 days | `active` | Visa is active, no action needed |
| 1-15 days | `expiring` | Visa expiring soon, notifications sent |
| < 0 days | `expired` | Visa has expired, user overstaying |

Status transitions are logged and can be monitored.

## Logging

### Log Files

- `scheduler/scheduler.log` - Visa monitoring job logs
- `scheduler/cron.log` - Cron scheduler logs

### Log Levels

- **INFO**: Normal operations, job executions, notifications sent
- **WARNING**: Missing expiry dates, skipped visas
- **ERROR**: Failed notifications, database errors
- **DEBUG**: Detailed processing information

### Example Log Output

```
2026-01-25 09:00:00 - scheduler.cron_scheduler - INFO - Executing scheduled visa monitoring job
2026-01-25 09:00:01 - scheduler.visa_monitor - INFO - Found 42 active visas to monitor
2026-01-25 09:00:01 - scheduler.visa_monitor - INFO - Updated visa 123 status: active → expiring
2026-01-25 09:00:02 - scheduler.visa_monitor - INFO - Sent notification to user 987654321 for visa 123
2026-01-25 09:00:05 - scheduler.visa_monitor - INFO - Daily monitoring completed. Checked: 42, Updated: 5, Notified: 3, Errors: 0
```

## Database Schema

### Tables Used

1. **visas**
   - `id` - Primary key
   - `user_id` - Foreign key to users
   - `country` - Destination country
   - `expiry_date` - Visa expiration date (DATE)
   - `days_remaining` - Cached days until expiry (INT)
   - `status` - Visa status (active/expiring/expired)

2. **notifications**
   - `id` - Primary key
   - `user_id` - Foreign key to users
   - `visa_id` - Foreign key to visas
   - `notification_type` - Type (e.g., `expiry_warning_15d`)
   - `message` - Notification text
   - `sent_at` - Timestamp

### Indexes

The following indexes optimize monitoring queries:

```sql
CREATE INDEX idx_visas_expiry ON visas(expiry_date) WHERE status = 'active';
CREATE INDEX idx_visas_days_remaining ON visas(days_remaining) WHERE status = 'active';
CREATE INDEX idx_notifications_visa ON notifications(visa_id, notification_type);
```

## Testing

### Manual Test

```bash
# From project root
python scheduler/visa_monitor.py
```

This will:
1. Connect to database
2. Find all active visas
3. Process each visa
4. Print statistics

### Unit Tests

```python
# TODO: Create test_visa_monitor.py
import pytest
from scheduler.visa_monitor import VisaMonitor

@pytest.mark.asyncio
async def test_monitor_visas():
    monitor = VisaMonitor()
    stats = await monitor.run_daily_check()

    assert stats['visas_checked'] >= 0
    assert stats['errors'] == 0
```

### Integration Test

1. Create test visas with expiry dates at 15, 7, 3 days from today
2. Run monitoring job
3. Verify notifications created in database
4. Verify Telegram messages sent (if bot connected)

## Deployment

### Docker Container

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY scheduler/requirements.txt scheduler/
RUN pip install -r scheduler/requirements.txt

COPY scheduler/ scheduler/
COPY db/ db/
COPY utils/ utils/

CMD ["python", "-m", "scheduler.cron_scheduler"]
```

### docker-compose.yml

```yaml
services:
  scheduler:
    build:
      context: .
      dockerfile: Dockerfile.scheduler
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/visa_bot
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
    depends_on:
      - postgres
    restart: always
```

### Systemd Service (Linux)

```ini
[Unit]
Description=Visa Monitoring Scheduler
After=network.target postgresql.service

[Service]
Type=simple
User=visa-bot
WorkingDirectory=/opt/visa-bot
ExecStart=/opt/visa-bot/venv/bin/python -m scheduler.cron_scheduler
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable visa-scheduler
sudo systemctl start visa-scheduler
sudo systemctl status visa-scheduler
```

## Configuration

### Environment Variables

- `DATABASE_URL` - PostgreSQL connection string
- `TELEGRAM_BOT_TOKEN` - Bot token for sending notifications
- `SCHEDULER_CRON_HOUR` - Hour to run daily job (default: 9)
- `SCHEDULER_CRON_MINUTE` - Minute to run daily job (default: 0)
- `SCHEDULER_TIMEZONE` - Timezone for cron (default: UTC)

### Custom Configuration

```python
scheduler = VisaMonitoringScheduler(
    telegram_bot=bot,
    cron_hour=10,        # 10:00 AM
    cron_minute=30,      # :30 minutes
    timezone='Asia/Jakarta'  # Indonesia time
)
```

## Monitoring & Alerts

### Health Checks

The scheduler service should be monitored for:

1. **Process uptime** - Is the scheduler running?
2. **Job execution** - Did the daily job run successfully?
3. **Error rate** - Are jobs failing?
4. **Notification delivery** - Are Telegram messages being sent?

### Prometheus Metrics (Future)

```python
# TODO: Add Prometheus metrics
from prometheus_client import Counter, Histogram

visas_checked_total = Counter('visas_checked_total', 'Total visas checked')
notifications_sent_total = Counter('notifications_sent_total', 'Total notifications sent')
monitoring_duration = Histogram('monitoring_duration_seconds', 'Monitoring job duration')
```

## Troubleshooting

### Issue: Job Not Running

**Check:**
1. Is the scheduler process running? `ps aux | grep cron_scheduler`
2. Check logs: `tail -f scheduler/cron.log`
3. Verify cron schedule: `scheduler.scheduler.print_jobs()`

### Issue: Notifications Not Sent

**Check:**
1. Is Telegram bot token valid?
2. Can bot send messages to user? (User must /start bot first)
3. Check `notifications` table for saved notifications
4. Review `scheduler/scheduler.log` for errors

### Issue: Duplicate Notifications

**Check:**
1. Verify duplicate prevention logic
2. Check `notifications` table for existing records
3. Ensure job max_instances=1 (no overlapping executions)

### Issue: Database Connection Errors

**Check:**
1. DATABASE_URL environment variable
2. PostgreSQL server running
3. Network connectivity
4. Database credentials

## Performance

### Current Metrics (Estimated)

- **Processing time**: ~50ms per visa
- **Memory usage**: ~50MB (base) + ~1MB per 1000 visas
- **Database queries**: 2 per visa (status update + notification check)

### Optimization Tips

1. **Batch queries** - Fetch all visas in one query
2. **Connection pooling** - Reuse database connections
3. **Async processing** - Process visas concurrently (future)
4. **Caching** - Cache user data to reduce queries

## Security

### Data Protection

- Visa data is stored encrypted (passwords use Fernet encryption)
- Logs do not contain sensitive information (passport numbers, passwords)
- Database connections use SSL in production

### Access Control

- Scheduler runs with minimal database permissions (SELECT, UPDATE, INSERT on specific tables)
- No root/admin access required
- Separate service account recommended

## Future Enhancements

### Phase 2

- [ ] Multiple notification channels (Email, WhatsApp)
- [ ] Customizable notification preferences (opt-in/opt-out)
- [ ] Notification templates in multiple languages
- [ ] Smart notification timing (based on user timezone)

### Phase 3

- [ ] Prometheus metrics integration
- [ ] Grafana dashboards for monitoring
- [ ] Slack/Discord webhook notifications for admins
- [ ] Auto-extension triggering (with user approval)

### Phase 4

- [ ] Machine learning for optimal notification timing
- [ ] Predictive alerts (visa application processing delays)
- [ ] Multi-country regulations tracking (holiday closures, etc.)

## Support

For issues, questions, or contributions:

- Check logs: `scheduler/scheduler.log`, `scheduler/cron.log`
- Review database: `SELECT * FROM notifications ORDER BY sent_at DESC;`
- Contact: Visa Bot Team

## License

Part of the Visa Assistant Bot project.

---

**Last Updated:** 2026-01-25
**Version:** 1.0
**Status:** Production Ready ✅
