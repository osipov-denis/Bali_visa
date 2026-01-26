"""
Visa Expiry Monitoring and Notification Service

This module provides automated daily monitoring of visa expiration dates
and sends proactive notifications to users at 15, 7, and 3 days before expiry.
"""

import asyncio
import logging
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from db.models import Visa, User, Notification, VisaExtension
from db.operations import get_db_session, update_visa, create_notification

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler/scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============================================================================
# NOTIFICATION TEMPLATES (Bilingual: EN/RU)
# ============================================================================

NOTIFICATION_TEMPLATES = {
    'en': {
        15: {
            'title': '⚠️ *Visa Expiration Alert* ⚠️',
            'message': """Your visa for *{country}* is expiring in {days} days!

📅 Expiry Date: {expiry_date}
⏰ Days Remaining: *{days} days*
📊 Status: {status}

📌 *What to do:*
• Start planning your visa extension
• Or book your return flight

✅ *Quick Actions:*
• Use /extend to extend your visa (one-click!)
• Use /status to check all your visas
• Contact us: /help

Stay informed and plan ahead! 🛡️"""
        },
        7: {
            'title': '⚠️⚠️ *Urgent: Visa Expiring Soon* ⚠️⚠️',
            'message': """Your visa for *{country}* is expiring in {days} days!

📅 Expiry Date: {expiry_date}
⏰ Days Remaining: *{days} days*
📊 Status: {status}

🔄 *Action Required:* Extend your visa or leave the country to avoid overstay penalties.

💰 *Overstay penalties in Indonesia:*
• $35 per day
• Risk of deportation
• Future visa bans

✅ *What you can do:*
• Use /extend to extend your visa (one-click!)
• Use /status to check all your visas
• Contact us: /help

Act now to avoid penalties! 🛡️"""
        },
        3: {
            'title': '🚨 *CRITICAL: Visa Expires in {days} Days* 🚨',
            'message': """Your visa for *{country}* is expiring VERY SOON!

📅 Expiry Date: {expiry_date}
⏰ Days Remaining: *{days} days*
📊 Status: {status}

🔴 *IMMEDIATE ACTION REQUIRED:*

You have only {days} days to:
1. Extend your visa immediately
2. OR leave the country before {expiry_date}

💰 *Overstay penalties in Indonesia:*
• $35 per day
• Risk of deportation and detention
• Future visa bans and blacklisting
• Fines up to $1,000+

✅ *URGENT ACTIONS:*
• Use /extend NOW to extend your visa
• Use /status to check visa details
• Get help: /help

⚠️ DO NOT OVERSTAY! Act immediately! 🚨"""
        }
    },
    'ru': {
        15: {
            'title': '⚠️ *Предупреждение о сроке визы* ⚠️',
            'message': """Срок действия вашей визы в *{country}* истекает через {days} дней!

📅 Дата истечения: {expiry_date}
⏰ Дней осталось: *{days} дней*
📊 Статус: {status}

📌 *Что делать:*
• Начните планировать продление визы
• Или забронируйте обратный рейс

✅ *Быстрые действия:*
• Используйте /extend для продления визы (в один клик!)
• Используйте /status для проверки всех виз
• Свяжитесь с нами: /help

Будьте в курсе и планируйте заранее! 🛡️"""
        },
        7: {
            'title': '⚠️⚠️ *Срочно: Виза скоро истекает* ⚠️⚠️',
            'message': """Срок действия вашей визы в *{country}* истекает через {days} дней!

📅 Дата истечения: {expiry_date}
⏰ Дней осталось: *{days} дней*
📊 Статус: {status}

🔄 *Требуется действие:* Продлите визу или покиньте страну, чтобы избежать штрафов за превышение срока.

💰 *Штрафы за превышение срока в Индонезии:*
• $35 в день
• Риск депортации
• Запреты на будущие визы

✅ *Что вы можете сделать:*
• Используйте /extend для продления визы (в один клик!)
• Используйте /status для проверки всех виз
• Свяжитесь с нами: /help

Действуйте сейчас, чтобы избежать штрафов! 🛡️"""
        },
        3: {
            'title': '🚨 *КРИТИЧНО: Виза истекает через {days} дня* 🚨',
            'message': """Срок действия вашей визы в *{country}* истекает ОЧЕНЬ СКОРО!

📅 Дата истечения: {expiry_date}
⏰ Дней осталось: *{days} дней*
📊 Статус: {status}

🔴 *НЕМЕДЛЕННЫЕ ДЕЙСТВИЯ ТРЕБУЮТСЯ:*

У вас есть только {days} дня, чтобы:
1. Немедленно продлить визу
2. ИЛИ покинуть страну до {expiry_date}

💰 *Штрафы за превышение срока в Индонезии:*
• $35 в день
• Риск депортации и задержания
• Запреты на будущие визы и черный список
• Штрафы до $1,000+

✅ *СРОЧНЫЕ ДЕЙСТВИЯ:*
• Используйте /extend СЕЙЧАС для продления визы
• Используйте /status для проверки деталей визы
• Получите помощь: /help

⚠️ НЕ ПРЕВЫШАЙТЕ СРОК! Действуйте немедленно! 🚨"""
        }
    }
}


class VisaMonitor:
    """
    Visa monitoring service that checks expiry dates and sends notifications.

    Features:
    - Daily scan of all active visas
    - Automatic status updates (active → expiring → expired)
    - Notifications at 15, 7, and 3 days before expiry
    - Duplicate notification prevention
    - Error handling and logging
    """

    # Notification thresholds (days before expiry)
    NOTIFICATION_THRESHOLDS = [15, 7, 3]

    def __init__(self, telegram_bot=None):
        """
        Initialize the visa monitor.

        Args:
            telegram_bot: Optional Telegram bot instance for sending notifications.
                         If None, notifications are only logged to database.
        """
        self.bot = telegram_bot
        self.stats = {
            'visas_checked': 0,
            'status_updates': 0,
            'notifications_sent': 0,
            'errors': 0
        }

    async def run_daily_check(self) -> Dict[str, int]:
        """
        Run the daily visa monitoring job.

        Returns:
            Statistics dictionary with counts of checked visas, updates, notifications.
        """
        logger.info("Starting daily visa monitoring job")
        self.stats = {
            'visas_checked': 0,
            'status_updates': 0,
            'notifications_sent': 0,
            'errors': 0
        }

        try:
            session = get_db_session()

            # Get all active visas
            active_visas = self._get_active_visas(session)
            logger.info(f"Found {len(active_visas)} active visas to monitor")

            for visa in active_visas:
                try:
                    await self._process_visa(session, visa)
                    self.stats['visas_checked'] += 1
                except Exception as e:
                    logger.error(f"Error processing visa {visa.id}: {str(e)}")
                    self.stats['errors'] += 1

            session.commit()

            logger.info(
                f"Daily monitoring completed. "
                f"Checked: {self.stats['visas_checked']}, "
                f"Updated: {self.stats['status_updates']}, "
                f"Notified: {self.stats['notifications_sent']}, "
                f"Errors: {self.stats['errors']}"
            )

            return self.stats

        except Exception as e:
            logger.error(f"Fatal error in daily monitoring job: {str(e)}")
            self.stats['errors'] += 1
            return self.stats
        finally:
            session.close()

    def _get_active_visas(self, session: Session) -> List[Visa]:
        """
        Get all visas that are currently active or expiring soon.

        Args:
            session: Database session

        Returns:
            List of Visa objects with status 'active' or 'expiring'
        """
        return session.query(Visa).filter(
            or_(
                Visa.status == 'active',
                Visa.status == 'expiring'
            )
        ).all()

    async def _process_visa(self, session: Session, visa: Visa):
        """
        Process a single visa: update status and send notifications if needed.

        Args:
            session: Database session
            visa: Visa object to process
        """
        if not visa.expiry_date:
            logger.warning(f"Visa {visa.id} has no expiry date, skipping")
            return

        # Calculate days until expiry
        today = date.today()
        days_remaining = (visa.expiry_date - today).days

        # Update days_remaining in database
        if visa.days_remaining != days_remaining:
            visa.days_remaining = days_remaining
            self.stats['status_updates'] += 1

        # Update visa status based on days remaining
        old_status = visa.status
        new_status = self._determine_status(days_remaining)

        if old_status != new_status:
            update_visa(session, visa.id, {'status': new_status})
            logger.info(f"Updated visa {visa.id} status: {old_status} → {new_status}")
            self.stats['status_updates'] += 1

        # Send notifications if threshold reached
        if new_status in ['active', 'expiring']:
            await self._check_and_send_notifications(session, visa, days_remaining)

    def _determine_status(self, days_remaining: int) -> str:
        """
        Determine visa status based on days until expiry.

        Args:
            days_remaining: Days until visa expires

        Returns:
            Status string: 'active', 'expiring', or 'expired'
        """
        if days_remaining < 0:
            return 'expired'
        elif days_remaining <= 15:
            return 'expiring'
        else:
            return 'active'

    async def _check_and_send_notifications(
        self,
        session: Session,
        visa: Visa,
        days_remaining: int
    ):
        """
        Check if notification should be sent and send it.

        Args:
            session: Database session
            visa: Visa object
            days_remaining: Days until expiry
        """
        # Check if days_remaining matches a threshold
        if days_remaining not in self.NOTIFICATION_THRESHOLDS:
            return

        # Check if notification already sent for this threshold
        notification_type = f"expiry_warning_{days_remaining}d"

        existing_notification = session.query(Notification).filter(
            and_(
                Notification.user_id == visa.user_id,
                Notification.visa_id == visa.id,
                Notification.notification_type == notification_type
            )
        ).first()

        if existing_notification:
            logger.debug(f"Notification {notification_type} already sent for visa {visa.id}")
            return

        # Send notification
        await self._send_notification(session, visa, days_remaining, notification_type)

    async def _send_notification(
        self,
        session: Session,
        visa: Visa,
        days_remaining: int,
        notification_type: str
    ):
        """
        Send notification to user via Telegram and save to database.

        Args:
            session: Database session
            visa: Visa object
            days_remaining: Days until expiry
            notification_type: Type of notification
        """
        try:
            # Get user to retrieve language preference
            user = session.query(User).filter(User.id == visa.user_id).first()
            if not user:
                logger.warning(f"User {visa.user_id} not found for visa {visa.id}")
                return

            # Get user's language preference (default to 'en')
            user_language = getattr(user, 'language', 'en') or 'en'

            # Create notification message in user's language
            message = self._create_notification_message(visa, days_remaining, user_language)

            # Send via Telegram bot if available
            if self.bot:
                try:
                    await self.bot.send_message(
                        chat_id=user.telegram_id,
                        text=message,
                        parse_mode='Markdown'
                    )
                    logger.info(f"Sent {user_language.upper()} notification to user {user.telegram_id} for visa {visa.id}")
                except Exception as e:
                    logger.error(f"Failed to send Telegram notification: {str(e)}")
                    # Continue to save notification in database even if sending fails

            # Save notification to database
            create_notification(
                session,
                user_id=visa.user_id,
                visa_id=visa.id,
                notification_type=notification_type,
                message=message
            )

            self.stats['notifications_sent'] += 1
            logger.info(f"Created notification {notification_type} for visa {visa.id}")

        except Exception as e:
            logger.error(f"Error sending notification for visa {visa.id}: {str(e)}")
            raise

    def _create_notification_message(self, visa: Visa, days_remaining: int, user_language: str = 'en') -> str:
        """
        Create notification message text based on user's language preference.

        Args:
            visa: Visa object
            days_remaining: Days until expiry
            user_language: User's preferred language ('en' or 'ru')

        Returns:
            Formatted notification message in user's language
        """
        # Get template for this threshold and language
        lang = user_language if user_language in ['en', 'ru'] else 'en'

        # Find the closest threshold (15, 7, or 3)
        threshold = min(self.NOTIFICATION_THRESHOLDS, key=lambda x: abs(x - days_remaining))

        template = NOTIFICATION_TEMPLATES[lang].get(threshold)
        if not template:
            # Fallback to English if template not found
            template = NOTIFICATION_TEMPLATES['en'][threshold]

        # Format the message with visa data
        title = template['title'].format(days=days_remaining)
        message_body = template['message'].format(
            country=visa.country,
            days=days_remaining,
            expiry_date=visa.expiry_date.strftime('%Y-%m-%d'),
            status=visa.status.upper()
        )

        return f"{title}\n\n{message_body}"


async def monitor_visas_job(bot=None):
    """
    Standalone job function for cron scheduling.

    Args:
        bot: Optional Telegram bot instance

    Returns:
        Statistics dictionary
    """
    monitor = VisaMonitor(telegram_bot=bot)
    return await monitor.run_daily_check()


# For testing: run the monitor manually
if __name__ == "__main__":
    async def test_monitor():
        """Test the visa monitor"""
        stats = await monitor_visas_job()
        print(f"\nMonitoring Statistics:")
        print(f"  Visas checked: {stats['visas_checked']}")
        print(f"  Status updates: {stats['status_updates']}")
        print(f"  Notifications sent: {stats['notifications_sent']}")
        print(f"  Errors: {stats['errors']}")

    asyncio.run(test_monitor())
