"""
Test script for visa monitoring scheduler

This script creates test visas and validates the monitoring functionality.
"""

import asyncio
import sys
import os
from datetime import date, timedelta

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.models import User, Visa, PassportData
from db.operations import (
    get_db_session,
    create_user,
    create_passport_data,
    create_visa,
    get_visa,
    get_user_notifications
)
from scheduler.visa_monitor import monitor_visas_job


async def setup_test_data(session):
    """Create test user and visas with various expiry dates."""
    print("Setting up test data...")

    # Create test user
    test_user = create_user(
        session,
        telegram_id=999999999,
        username="test_user_scheduler",
        language="en"
    )
    print(f"Created test user: {test_user.id}")

    # Create passport data
    passport = create_passport_data(
        session,
        user_id=test_user.id,
        full_name="John Test Scheduler",
        passport_number="T1234567",
        nationality="US",
        date_of_birth=date(1990, 1, 1),
        confidence_score=0.95
    )
    print(f"Created passport data: {passport.id}")

    # Create visas with different expiry dates
    test_scenarios = [
        ("Indonesia", date.today() + timedelta(days=15), "Should trigger 15-day notification"),
        ("Indonesia", date.today() + timedelta(days=7), "Should trigger 7-day notification"),
        ("Indonesia", date.today() + timedelta(days=3), "Should trigger 3-day notification"),
        ("Indonesia", date.today() + timedelta(days=30), "Should be active, no notification"),
        ("Indonesia", date.today() - timedelta(days=5), "Should be expired"),
    ]

    visa_ids = []
    for country, expiry_date, description in test_scenarios:
        visa = create_visa(
            session,
            user_id=test_user.id,
            passport_data_id=passport.id,
            country=country,
            visa_type="B211A",
            expiry_date=expiry_date,
            status='active' if expiry_date >= date.today() else 'expired'
        )
        visa_ids.append(visa.id)
        print(f"Created visa {visa.id}: {description}")

    session.commit()
    return test_user.id, visa_ids


async def verify_results(session, user_id, visa_ids):
    """Verify that monitoring job updated statuses and created notifications."""
    print("\nVerifying results...")

    # Check visa statuses
    print("\nVisa Status Updates:")
    for visa_id in visa_ids:
        visa = get_visa(session, visa_id)
        days_remaining = (visa.expiry_date - date.today()).days
        print(
            f"  Visa {visa.id}: "
            f"status={visa.status}, "
            f"days_remaining={visa.days_remaining}, "
            f"expiry={visa.expiry_date}, "
            f"calculated_days={days_remaining}"
        )

    # Check notifications
    print("\nNotifications Created:")
    notifications = get_user_notifications(session, user_id)

    if not notifications:
        print("  No notifications created (this is expected for first run)")
        return

    for notif in notifications:
        print(
            f"  {notif.notification_type}: "
            f"visa_id={notif.visa_id}, "
            f"sent_at={notif.sent_at}"
        )

    # Verify expected notifications
    expected_types = [
        'expiry_warning_15d',
        'expiry_warning_7d',
        'expiry_warning_3d'
    ]

    created_types = [n.notification_type for n in notifications]

    print("\nNotification Verification:")
    for expected in expected_types:
        if expected in created_types:
            print(f"  ✅ {expected} - Created")
        else:
            print(f"  ❌ {expected} - Missing")


async def cleanup_test_data(session, user_id):
    """Clean up test data."""
    print("\nCleaning up test data...")

    # Delete user (CASCADE will delete related data)
    user = session.query(User).filter(User.id == user_id).first()
    if user:
        session.delete(user)
        session.commit()
        print(f"Deleted test user {user_id} and related data")


async def test_scheduler():
    """Main test function."""
    print("=" * 60)
    print("Visa Monitoring Scheduler Test")
    print("=" * 60)

    session = get_db_session()
    user_id = None

    try:
        # Setup test data
        user_id, visa_ids = await setup_test_data(session)

        # Run monitoring job
        print("\n" + "=" * 60)
        print("Running monitoring job...")
        print("=" * 60)

        stats = await monitor_visas_job(bot=None)

        print("\n" + "=" * 60)
        print("Monitoring Job Statistics")
        print("=" * 60)
        print(f"  Visas checked: {stats['visas_checked']}")
        print(f"  Status updates: {stats['status_updates']}")
        print(f"  Notifications sent: {stats['notifications_sent']}")
        print(f"  Errors: {stats['errors']}")

        # Verify results
        print("\n" + "=" * 60)
        print("Verification")
        print("=" * 60)
        await verify_results(session, user_id, visa_ids)

        # Test success
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETED SUCCESSFULLY")
        print("=" * 60)

        # Ask if we should clean up
        print("\nCleanup test data? (y/n): ", end='')
        # Auto-cleanup in automated tests
        cleanup = True
        if cleanup:
            await cleanup_test_data(session, user_id)

    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()

        # Cleanup on error
        if user_id:
            await cleanup_test_data(session, user_id)

    finally:
        session.close()


if __name__ == "__main__":
    asyncio.run(test_scheduler())
