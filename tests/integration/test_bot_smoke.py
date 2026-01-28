"""
Smoke test для Telegram бота - проверка базовой функциональности
Без pytest - чистый Python
"""
import os
import sys
import asyncio

# Add app path
sys.path.insert(0, '/app')


# ============================================================================
# TESTS
# ============================================================================

async def test_database():
    """Test database connection and tables"""
    print("\n🔍 Testing: Database Connection")
    print("-" * 40)

    try:
        from telegram_bot.database import engine
        from sqlalchemy import text

        with engine.connect() as conn:
            # Test basic connection
            result = conn.execute(text("SELECT 1"))
            assert result.scalar() == 1
            print("✅ Database connection: OK")

            # Check tables exist
            tables = conn.execute(text("""
                SELECT tablename FROM pg_tables
                WHERE schemaname = 'public'
                ORDER BY tablename
            """))
            table_list = [row[0] for row in tables]
            print(f"📊 Tables found: {len(table_list)}")
            for table in table_list:
                print(f"   - {table}")

            # Check passport_data specifically
            if 'passport_data' in table_list:
                result = conn.execute(text("SELECT COUNT(*) FROM passport_data"))
                count = result.scalar()
                print(f"📄 Passports in DB: {count}")
            else:
                print("⚠️  passport_data table NOT found!")
                return False

        print("✅ PASSED: Database")
        return True

    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_handlers():
    """Test handlers can be imported"""
    print("\n🔍 Testing: Handlers Import")
    print("-" * 40)

    try:
        from telegram_bot import handlers
        print("✅ Handlers module imported")

        # Check key handlers exist
        assert hasattr(handlers, 'start_command'), "start_command not found"
        assert hasattr(handlers, 'handle_passport_upload'), "handle_passport_upload not found"
        print("✅ Key handlers exist")

        print("✅ PASSED: Handlers")
        return True

    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_ocr():
    """Test OCR module"""
    print("\n🔍 Testing: OCR Module")
    print("-" * 40)

    try:
        from OCR.passport_ocr import extract_passport_data
        print("✅ OCR module imported")
        print("✅ PASSED: OCR")
        return True

    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_env():
    """Test environment variables"""
    print("\n🔍 Testing: Environment Variables")
    print("-" * 40)

    try:
        from telegram_bot.config import (
            TELEGRAM_BOT_TOKEN,
            DATABASE_URL,
            REDIS_URL,
            EVISA_API_URL
        )

        print(f"✅ TELEGRAM_BOT_TOKEN: {'***' + TELEGRAM_BOT_TOKEN[-4:]}")
        print(f"✅ DATABASE_URL: {DATABASE_URL[:30]}...")
        print(f"✅ REDIS_URL: {REDIS_URL[:30]}...")
        print(f"✅ EVISA_API_URL: {EVISA_API_URL}")

        print("✅ PASSED: Environment")
        return True

    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_bot_logs():
    """Check bot logs for errors"""
    print("\n🔍 Testing: Bot Logs (last 20 lines)")
    print("-" * 40)

    import subprocess

    try:
        # Get bot logs
        result = subprocess.run(
            ['docker-compose', 'logs', '--tail=20', 'telegram-bot'],
            capture_output=True,
            text=True,
            timeout=5
        )

        logs = result.stdout

        # Check for errors
        errors = []
        for line in logs.split('\n'):
            if 'error' in line.lower() or 'exception' in line.lower():
                if 'getupdates' not in line.lower():  # Ignore polling logs
                    errors.append(line)

        if errors:
            print(f"⚠️  Found {len(errors)} potential errors:")
            for error in errors[:5]:  # Show first 5
                print(f"   {error}")
        else:
            print("✅ No critical errors in logs")

        print("✅ PASSED: Logs check")
        return True

    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


# ============================================================================
# RUN ALL TESTS
# ============================================================================

async def run_all_tests():
    """Run all smoke tests"""
    print("\n" + "="*60)
    print("🧪 SMOKE TESTS FOR VISA BOT")
    print("="*60)

    tests = [
        ("Environment Variables", test_env),
        ("Database", test_database),
        ("Handlers", test_handlers),
        ("OCR Module", test_ocr),
        ("Bot Logs", test_bot_logs),
    ]

    results = {}
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results[test_name] = result
        except Exception as e:
            print(f"❌ Test {test_name} crashed: {e}")
            results[test_name] = False

    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)

    passed = sum(1 for r in results.values() if r)
    total = len(results)

    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")

    print(f"\n📈 Total: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        print("\n🔧 NEXT STEPS:")
        if not results.get("Database"):
            print("   - Check database connection")
        if not results.get("Handlers"):
            print("   - Fix import errors in handlers")
        if not results.get("OCR Module"):
            print("   - Fix NumPy/OpenCV compatibility")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(run_all_tests())
    sys.exit(exit_code)
