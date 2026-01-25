"""
Test script to verify database migration to PostgreSQL models.

This script tests that the new database.py wrapper works correctly
with the PostgreSQL schema from db/.
"""
import sys
import os
from datetime import date

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from telegram_bot import database

def test_database_migration():
    """Test all database operations."""
    print("=" * 60)
    print("Testing Database Migration to PostgreSQL")
    print("=" * 60)

    # Test 1: Initialize database
    print("\n1. Initializing database...")
    try:
        database.init_db()
        print("   ✅ Database initialized successfully")
    except Exception as e:
        print(f"   ❌ Failed to initialize database: {e}")
        return False

    # Test 2: Create user
    print("\n2. Creating test user...")
    try:
        user = database.create_or_update_user(
            telegram_id=12345,
            telegram_username="test_user",
            language="en"
        )
        print(f"   ✅ User created: {user.username} (telegram_id={user.telegram_id})")
    except Exception as e:
        print(f"   ❌ Failed to create user: {e}")
        return False

    # Test 3: Get user
    print("\n3. Retrieving user...")
    try:
        user = database.get_user(12345)
        if user:
            print(f"   ✅ User retrieved: {user.username}")
        else:
            print("   ❌ User not found")
            return False
    except Exception as e:
        print(f"   ❌ Failed to retrieve user: {e}")
        return False

    # Test 4: Create passport data
    print("\n4. Creating passport data...")
    try:
        passport = database.create_passport_data(
            telegram_id=12345,
            full_name="IVANOV IVAN PETROVICH",
            passport_number="75 1234567",
            birth_date=date(1990, 3, 15),
            nationality="RUS",
            gender="M",
            passport_expiry=date(2030, 5, 20),
            passport_photo_file_id="test_file_id_123",
            ocr_confidence=0.94
        )
        print(f"   ✅ Passport created: {passport.full_name} ({passport.passport_number})")
    except Exception as e:
        print(f"   ❌ Failed to create passport: {e}")
        return False

    # Test 5: Get passport data
    print("\n5. Retrieving passport data...")
    try:
        passport = database.get_passport_data(12345)
        if passport:
            print(f"   ✅ Passport retrieved: {passport.full_name}")
        else:
            print("   ❌ Passport not found")
            return False
    except Exception as e:
        print(f"   ❌ Failed to retrieve passport: {e}")
        return False

    # Test 6: Create visa
    print("\n6. Creating visa...")
    try:
        visa = database.create_visa(
            telegram_id=12345,
            country_code="ID",
            visa_type="e-visa-b211a",
            status="pending",
            passport_data_id=passport.id,
            email="test@example.com",
            payment_link="https://example.com/pay"
        )
        print(f"   ✅ Visa created: {visa.visa_type} for {visa.country_code}")
    except Exception as e:
        print(f"   ❌ Failed to create visa: {e}")
        return False

    # Test 7: Get user visas
    print("\n7. Retrieving user visas...")
    try:
        visas = database.get_user_visas(12345)
        print(f"   ✅ Found {len(visas)} visa(s)")
    except Exception as e:
        print(f"   ❌ Failed to retrieve visas: {e}")
        return False

    # Test 8: Add visa document
    print("\n8. Adding visa document...")
    try:
        doc = database.add_visa_document(
            visa_id=visa.id,
            document_type="photo",
            file_id="photo_file_id_456",
            file_size=102400
        )
        print(f"   ✅ Document added: {doc.document_type}")
    except Exception as e:
        print(f"   ❌ Failed to add document: {e}")
        return False

    # Test 9: Update visa status
    print("\n9. Updating visa status...")
    try:
        updated_visa = database.update_visa_status(
            visa_id=visa.id,
            status="active",
            issue_date=date(2026, 1, 25),
            expiry_date=date(2026, 3, 25)
        )
        print(f"   ✅ Visa status updated: {updated_visa.status}")
        if updated_visa.days_remaining:
            print(f"      Days remaining: {updated_visa.days_remaining}")
    except Exception as e:
        print(f"   ❌ Failed to update visa: {e}")
        return False

    # Test 10: Delete user (cleanup)
    print("\n10. Cleaning up test data...")
    try:
        result = database.delete_user(12345)
        if result:
            print("   ✅ Test user deleted successfully (CASCADE)")
        else:
            print("   ⚠️  User already deleted")
    except Exception as e:
        print(f"   ❌ Failed to delete user: {e}")
        return False

    print("\n" + "=" * 60)
    print("✅ All tests passed! Database migration successful.")
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = test_database_migration()
    sys.exit(0 if success else 1)
