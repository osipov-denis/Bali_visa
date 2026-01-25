"""
Cron Scheduler for Visa Monitoring Service

This module sets up and runs the automated cron job for daily visa monitoring.
Uses APScheduler for robust job scheduling with error handling and logging.
"""

import asyncio
import logging
import signal
import sys
import os
from datetime import time
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scheduler.visa_monitor import monitor_visas_job

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler/cron.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class VisaMonitoringScheduler:
    """
    Scheduler service for automated visa monitoring.

    Features:
    - Daily cron job at configurable time (default: 9:00 AM)
    - Graceful shutdown handling
    - Job execution logging
    - Error recovery
    - Manual job triggering
    """

    def __init__(
        self,
        telegram_bot=None,
        cron_hour: int = 9,
        cron_minute: int = 0,
        timezone: str = 'UTC'
    ):
        """
        Initialize the scheduler.

        Args:
            telegram_bot: Telegram bot instance for sending notifications
            cron_hour: Hour to run daily job (0-23)
            cron_minute: Minute to run daily job (0-59)
            timezone: Timezone for cron schedule
        """
        self.bot = telegram_bot
        self.scheduler = AsyncIOScheduler(timezone=timezone)
        self.cron_hour = cron_hour
        self.cron_minute = cron_minute
        self.is_running = False

        # Add event listeners
        self.scheduler.add_listener(
            self._job_executed_listener,
            EVENT_JOB_EXECUTED
        )
        self.scheduler.add_listener(
            self._job_error_listener,
            EVENT_JOB_ERROR
        )

    def start(self):
        """Start the scheduler and add jobs."""
        logger.info("Starting visa monitoring scheduler")

        # Add daily monitoring job
        self.scheduler.add_job(
            func=self._run_monitoring_job,
            trigger=CronTrigger(
                hour=self.cron_hour,
                minute=self.cron_minute
            ),
            id='daily_visa_monitoring',
            name='Daily Visa Monitoring',
            replace_existing=True,
            max_instances=1  # Prevent overlapping executions
        )

        logger.info(
            f"Scheduled daily monitoring job at {self.cron_hour:02d}:{self.cron_minute:02d} UTC"
        )

        self.scheduler.start()
        self.is_running = True
        logger.info("Scheduler started successfully")

    async def _run_monitoring_job(self):
        """Wrapper for the monitoring job with logging."""
        logger.info("Executing scheduled visa monitoring job")
        try:
            stats = await monitor_visas_job(self.bot)
            logger.info(
                f"Monitoring job completed. "
                f"Stats: {stats}"
            )
        except Exception as e:
            logger.error(f"Error in monitoring job: {str(e)}", exc_info=True)
            raise

    def _job_executed_listener(self, event):
        """Listener for successful job executions."""
        logger.info(
            f"Job '{event.job_id}' executed successfully at {event.scheduled_run_time}"
        )

    def _job_error_listener(self, event):
        """Listener for failed job executions."""
        logger.error(
            f"Job '{event.job_id}' failed with exception: {event.exception}",
            exc_info=True
        )

    async def run_job_now(self):
        """
        Manually trigger the monitoring job immediately.

        Returns:
            Statistics dictionary from the monitoring job
        """
        logger.info("Manually triggering visa monitoring job")
        return await self._run_monitoring_job()

    def stop(self):
        """Stop the scheduler gracefully."""
        logger.info("Stopping scheduler")
        self.scheduler.shutdown(wait=True)
        self.is_running = False
        logger.info("Scheduler stopped")

    async def run_forever(self):
        """
        Run the scheduler indefinitely.

        This method blocks until interrupted by SIGTERM or SIGINT.
        """
        self.start()

        # Setup signal handlers for graceful shutdown
        loop = asyncio.get_event_loop()

        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, initiating shutdown")
            self.stop()
            loop.stop()

        signal.signal(signal.SIGTERM, signal_handler)
        signal.signal(signal.SIGINT, signal_handler)

        logger.info("Scheduler running. Press Ctrl+C to stop.")

        try:
            # Keep the event loop running
            while self.is_running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
        finally:
            self.stop()


async def main():
    """
    Main entry point for the scheduler service.

    Usage:
        python -m scheduler.cron_scheduler
    """
    logger.info("Initializing visa monitoring scheduler service")

    # Initialize scheduler (without bot for standalone mode)
    # In production, pass the bot instance here
    scheduler = VisaMonitoringScheduler(
        telegram_bot=None,  # TODO: Initialize bot in production
        cron_hour=9,  # 9:00 AM UTC
        cron_minute=0,
        timezone='UTC'
    )

    # Run forever
    await scheduler.run_forever()


if __name__ == "__main__":
    asyncio.run(main())
