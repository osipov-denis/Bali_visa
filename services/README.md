# Services Module

Business logic and integration services for the Visa Assistant Bot.

## 📁 Structure

```
services/
├── __init__.py          # Module exports
├── ocr_service.py       # Async OCR wrapper with Redis cache
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## 🔧 OCR Service

### Features

- **Async Wrapper**: Runs CPU-bound OCR in ThreadPoolExecutor without blocking event loop
- **Redis Caching**: 24-hour TTL cache using Telegram file_id as key
- **Prometheus Metrics**: Processing time, confidence histograms, cache hit rate
- **Error Handling**: Timeout protection, retry logic, detailed logging

### Installation

```bash
pip install -r services/requirements.txt
```

**Dependencies:**
- `redis[hiredis]>=5.0.0` - Async Redis client
- `prometheus-client>=0.19.0` - Metrics
- `aiofiles>=23.0.0` - Async file operations

### Configuration

Set environment variable:

```bash
export REDIS_URL="redis://localhost:6379/0"
# Or in .env file:
# REDIS_URL=redis://localhost:6379/0
```

### Usage

#### Basic Example

```python
from services.ocr_service import scan_passport_async

# Scan passport with caching
result = await scan_passport_async(
    file_path="passport.jpg",
    file_id="AgACAgIAAxkBAAIBY2..."  # Telegram file_id (recommended for cache)
)

# Access results
print(result['final']['passport_number'])  # 767796374
print(result['final']['full_name'])        # OSIPOV DENIS
print(result['final']['confidence'])       # 0.85
print(result['cached'])                    # False (first time), True (second time)
```

#### With Telegram Bot

```python
from telegram import Update
from telegram.ext import ContextTypes
from services.ocr_service import scan_passport_async

async def handle_passport_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Download file
    file = await update.message.photo[-1].get_file()
    file_path = await file.download_to_drive()

    # Scan with OCR (uses file.file_id for caching)
    result = await scan_passport_async(
        file_path=str(file_path),
        file_id=file.file_id  # Cache key
    )

    # Show results to user
    if result['final']['confidence'] > 0.7:
        await update.message.reply_text(
            f"✅ Passport recognized!\n"
            f"Number: {result['final']['passport_number']}\n"
            f"Name: {result['final']['full_name']}\n"
            f"DOB: {result['final']['date_of_birth']}\n"
            f"Confidence: {result['final']['confidence']:.0%}\n"
            f"{'(from cache)' if result['cached'] else '(processed)'}"
        )
    else:
        await update.message.reply_text(
            "⚠️ Low confidence. Please upload a clearer photo."
        )
```

#### Advanced Configuration

```python
from services.ocr_service import configure_redis, scan_passport_async

# Configure Redis connection
configure_redis("redis://localhost:6379/0")

# Scan with custom engines
result = await scan_passport_async(
    file_path="passport.pdf",
    file_id="BAACAgIAAxkBAAIBY2...",
    engines=['easyocr', 'doctr', 'rapidocr'],  # Custom engine list
    use_cache=True  # Enable/disable cache
)
```

#### Cache Management

```python
from services.ocr_service import get_cache_stats, clear_cache

# Get cache statistics
stats = await get_cache_stats()
print(f"Cache hit rate: {stats['cache_hit_rate']:.0%}")
print(f"Hits: {stats['cache_hits']}, Misses: {stats['cache_misses']}")

# Clear specific file cache
await clear_cache(file_id="AgACAgIAAxkBAAIBY2...")

# Clear all OCR cache
await clear_cache(pattern="ocr:passport:*")
```

#### Shutdown

```python
from services.ocr_service import shutdown

# Cleanup resources on app shutdown
await shutdown()
```

### Response Format

```python
{
    'final': {
        'passport_number': '767796374',
        'full_name': 'OSIPOV DENIS',
        'surname': 'OSIPOV',
        'given_names': 'DENIS',
        'nationality': 'RUS',
        'date_of_birth': '14/07/1985',
        'expiry_date': '13/06/2032',
        'sex': 'M',
        'place_of_birth': 'ЧУВАШСКАЯ АССР / USSR',
        'issuing_authority': 'МВД 21012',
        'issue_date': '14.06.2022',
        'confidence': 0.85,
        'engine': 'majority_vote (3 engines)',
        'processing_time': 12.5,
        ...
    },
    'engine_results': {
        'easyocr': {...},
        'doctr': {...},
        'rapidocr': {...}
    },
    'agreement_score': 0.92,
    'engines_used': ['easyocr', 'doctr', 'rapidocr'],
    'best_engine': 'easyocr',
    'total_time': 12.5,
    'verification': {
        'passport_number': {
            'value': '767796374',
            'engines': ['easyocr', 'doctr'],
            'agreed': True,
            'agreement_ratio': 0.67
        },
        ...
    },
    'cached': False  # True if from cache
}
```

### Metrics (Prometheus)

The service exports Prometheus metrics:

- `ocr_processing_seconds` - Histogram of processing time
- `ocr_confidence_score` - Histogram of confidence scores
- `ocr_cache_hits_total` - Counter of cache hits
- `ocr_cache_misses_total` - Counter of cache misses
- `ocr_errors_total` - Counter of errors by type
- `ocr_processing_active` - Gauge of active OCR operations

Access metrics at `/metrics` endpoint (if Prometheus integration is set up).

### Performance

**Without Cache:**
- First scan: 10-20 seconds (3 OCR engines in parallel)
- CPU-bound, runs in ThreadPoolExecutor
- Does not block Telegram bot event loop

**With Cache:**
- Subsequent scans: <100ms (Redis lookup)
- Cache hit rate: >50% expected for repeat uploads
- 24-hour TTL (configurable)

### Error Handling

```python
from services.ocr_service import scan_passport_async, OCRServiceError

try:
    result = await scan_passport_async("passport.jpg", file_id="test")
except FileNotFoundError:
    print("File not found")
except OCRServiceError as e:
    print(f"OCR failed: {e}")
except asyncio.TimeoutError:
    print("OCR timeout (>60s)")
```

### Testing

```bash
# Run self-test
python services/ocr_service.py --test

# Expected output:
# ========================================
# OCR SERVICE TEST
# ========================================
# Test 1: First scan (cache MISS expected)
#   Passport: 767796374
#   Confidence: 85%
#   Cached: False
#   Time: 12.5s
#
# Test 2: Second scan (cache HIT expected)
#   Passport: 767796374
#   Cached: True
#
# Test 3: Cache statistics
#   Redis connected: True
#   Cache hit rate: 50%
#   Cache hits: 1
#   Cache misses: 1
# ========================================
# TEST COMPLETE
# ========================================
```

### Integration with Database

After OCR, save results to database:

```python
from services.ocr_service import scan_passport_async
from db.operations import save_passport_data

# Scan passport
result = await scan_passport_async(file_path, file_id)

# Save to database
passport_id = save_passport_data(
    user_id=user_id,
    passport_number=result['final']['passport_number'],
    full_name=result['final']['full_name'],
    nationality=result['final']['nationality'],
    date_of_birth=result['final']['date_of_birth'],
    expiry_date=result['final']['expiry_date'],
    sex=result['final']['sex'],
    place_of_birth=result['final']['place_of_birth'],
    issuing_authority=result['final']['issuing_authority'],
    telegram_file_id=file_id,
    ocr_confidence=result['final']['confidence']
)
```

## 🔜 Future Services

- `captcha_solver.py` - 2captcha integration
- `email_service.py` - mail.tm temporary email
- `evisa_api_client.py` - Client for evisa-api service
- `notification_service.py` - Push notifications via Telegram
- `payment_service.py` - Payment processing

## 📝 Development Notes

### Adding New Services

1. Create `new_service.py` in `services/`
2. Add to `__init__.py` exports
3. Update `requirements.txt` if needed
4. Document in this README

### Best Practices

- All services should be async-first
- Use dependency injection for configuration
- Export Prometheus metrics where applicable
- Provide comprehensive error handling
- Include self-test CLI command
- Document with examples

## 🐛 Troubleshooting

### Redis Connection Failed

```
WARNING: Redis connection failed: Connection refused - caching disabled
```

**Solution:** Start Redis server or check REDIS_URL environment variable.

```bash
# Install Redis (Ubuntu/Debian)
sudo apt-get install redis-server
sudo systemctl start redis

# Or use Docker
docker run -d -p 6379:6379 redis:alpine
```

### OCR Module Not Available

```
ERROR: OCR module not installed
```

**Solution:** Install OCR dependencies:

```bash
pip install easyocr rapidocr-onnxruntime python-doctr[torch]
```

### Prometheus Metrics Not Working

```
WARNING: prometheus-client not installed - metrics disabled
```

**Solution:** Install Prometheus client:

```bash
pip install prometheus-client
```

Metrics will work silently without it (dummy metrics), but won't export data.

---

**Last updated:** 2026-01-25
**Version:** 1.0
**Status:** ✅ Production Ready
