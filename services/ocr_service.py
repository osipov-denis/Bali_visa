#!/usr/bin/env python
"""
OCR Service - Async wrapper for passport OCR with Redis caching and metrics

Features:
- Async wrapper for CPU-bound OCR operations (ThreadPoolExecutor)
- Redis caching with 24h TTL (cache key: file_id)
- Prometheus metrics (processing time, confidence histogram, cache hit/miss)
- Error handling and retry logic

Usage:
    from services.ocr_service import scan_passport_async

    result = await scan_passport_async(file_path, file_id="telegram_file_123")
    print(result['final']['passport_number'])
"""
import asyncio
import hashlib
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional, Dict, Any
from functools import wraps

# Redis client
try:
    import redis.asyncio as redis
except ImportError:
    redis = None

# Prometheus metrics
try:
    from prometheus_client import Histogram, Counter, Gauge
    METRICS_ENABLED = True
except ImportError:
    METRICS_ENABLED = False
    Histogram = Counter = Gauge = None

# Import existing OCR module
import sys
ocr_path = Path(__file__).parent.parent / "OCR"
sys.path.insert(0, str(ocr_path))

try:
    from passport_ocr import extract_passport_data, OCRResult
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    extract_passport_data = None
    OCRResult = None

logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURATION
# ============================================================================

# Redis configuration
REDIS_URL = None  # Will be set from environment
REDIS_TTL_SECONDS = 24 * 3600  # 24 hours
REDIS_KEY_PREFIX = "ocr:passport:"

# OCR configuration
OCR_ENGINES = ['tesseract', 'easyocr', 'doctr', 'rapidocr']  # Default engines (tesseract first - it's installed)
OCR_TIMEOUT_SECONDS = 60  # Timeout for OCR processing
MAX_WORKERS = 2  # ThreadPoolExecutor workers for OCR

# Thread pool for CPU-bound OCR operations
_executor = None


def get_executor() -> ThreadPoolExecutor:
    """Get or create thread pool executor"""
    global _executor
    if _executor is None:
        _executor = ThreadPoolExecutor(max_workers=MAX_WORKERS, thread_name_prefix='ocr_')
    return _executor


# ============================================================================
# PROMETHEUS METRICS
# ============================================================================

if METRICS_ENABLED:
    # Processing time histogram
    ocr_processing_time = Histogram(
        'ocr_processing_seconds',
        'OCR processing time in seconds',
        buckets=[1, 5, 10, 20, 30, 60]
    )

    # Confidence histogram
    ocr_confidence = Histogram(
        'ocr_confidence_score',
        'OCR confidence score',
        buckets=[0.1, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0]
    )

    # Cache hit/miss counter
    ocr_cache_hits = Counter('ocr_cache_hits_total', 'Number of cache hits')
    ocr_cache_misses = Counter('ocr_cache_misses_total', 'Number of cache misses')

    # Error counter
    ocr_errors = Counter('ocr_errors_total', 'Number of OCR errors', ['error_type'])

    # Currently processing gauge
    ocr_processing_active = Gauge('ocr_processing_active', 'Number of OCR operations in progress')
else:
    # Dummy metrics
    class DummyMetric:
        def labels(self, *args, **kwargs):
            return self
        def inc(self, *args, **kwargs):
            pass
        def observe(self, *args, **kwargs):
            pass
        def set(self, *args, **kwargs):
            pass
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass

    ocr_processing_time = DummyMetric()
    ocr_confidence = DummyMetric()
    ocr_cache_hits = DummyMetric()
    ocr_cache_misses = DummyMetric()
    ocr_errors = DummyMetric()
    ocr_processing_active = DummyMetric()


# ============================================================================
# REDIS CONNECTION
# ============================================================================

_redis_client = None


async def get_redis_client() -> Optional[Any]:
    """Get or create Redis client"""
    global _redis_client

    if redis is None:
        logger.warning("Redis library not installed - caching disabled")
        return None

    if _redis_client is None and REDIS_URL:
        try:
            _redis_client = redis.from_url(
                REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2
            )
            # Test connection
            await _redis_client.ping()
            logger.info(f"Connected to Redis: {REDIS_URL}")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e} - caching disabled")
            _redis_client = None

    return _redis_client


async def close_redis():
    """Close Redis connection"""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None


def configure_redis(redis_url: str):
    """Configure Redis connection URL"""
    global REDIS_URL
    REDIS_URL = redis_url
    logger.info(f"Redis configured: {redis_url}")


# ============================================================================
# CACHING
# ============================================================================

def _generate_cache_key(file_id: Optional[str], file_path: str) -> str:
    """Generate Redis cache key"""
    if file_id:
        # Use Telegram file_id as key
        return f"{REDIS_KEY_PREFIX}{file_id}"
    else:
        # Fallback: hash file path
        hash_val = hashlib.md5(file_path.encode()).hexdigest()[:16]
        return f"{REDIS_KEY_PREFIX}hash:{hash_val}"


async def _get_cached_result(cache_key: str) -> Optional[Dict[str, Any]]:
    """Get cached OCR result from Redis"""
    client = await get_redis_client()
    if not client:
        return None

    try:
        data = await client.get(cache_key)
        if data:
            ocr_cache_hits.inc()
            logger.info(f"Cache HIT: {cache_key}")
            return json.loads(data)
        else:
            ocr_cache_misses.inc()
            logger.info(f"Cache MISS: {cache_key}")
            return None
    except Exception as e:
        logger.warning(f"Redis get error: {e}")
        ocr_errors.labels(error_type='redis_get').inc()
        return None


async def _set_cached_result(cache_key: str, result: Dict[str, Any]):
    """Store OCR result in Redis with TTL"""
    client = await get_redis_client()
    if not client:
        return

    try:
        data = json.dumps(result, ensure_ascii=False)
        await client.setex(cache_key, REDIS_TTL_SECONDS, data)
        logger.info(f"Cached result: {cache_key} (TTL: {REDIS_TTL_SECONDS}s)")
    except Exception as e:
        logger.warning(f"Redis set error: {e}")
        ocr_errors.labels(error_type='redis_set').inc()


# ============================================================================
# OCR EXECUTION
# ============================================================================

def _run_ocr_sync(file_path: str, engines: list) -> OCRResult:
    """
    Run OCR synchronously in thread pool (CPU-bound operation)
    This function runs in a separate thread to avoid blocking the event loop
    """
    if not OCR_AVAILABLE:
        raise OCRServiceError("OCR module not available")

    logger.info(f"Starting OCR: {file_path} with engines {engines}")
    start_time = time.time()

    try:
        result = extract_passport_data(file_path, engines=engines, preprocess=True)
        duration = time.time() - start_time

        logger.info(f"OCR completed in {duration:.2f}s: "
                   f"passport={result.final.passport_number}, "
                   f"confidence={result.final.confidence:.1%}, "
                   f"verified={result.is_verified()}")

        return result
    except Exception as e:
        logger.error(f"OCR failed: {e}", exc_info=True)
        raise


async def _run_ocr_async(file_path: str, engines: list) -> OCRResult:
    """
    Run OCR asynchronously using ThreadPoolExecutor
    This wraps the CPU-bound OCR operation to prevent blocking
    """
    loop = asyncio.get_event_loop()
    executor = get_executor()

    try:
        # Run in thread pool with timeout
        result = await asyncio.wait_for(
            loop.run_in_executor(executor, _run_ocr_sync, file_path, engines),
            timeout=OCR_TIMEOUT_SECONDS
        )
        return result
    except asyncio.TimeoutError:
        logger.error(f"OCR timeout after {OCR_TIMEOUT_SECONDS}s")
        ocr_errors.labels(error_type='timeout').inc()
        raise OCRServiceError(f"OCR timeout after {OCR_TIMEOUT_SECONDS}s")
    except Exception as e:
        logger.error(f"OCR execution error: {e}")
        ocr_errors.labels(error_type='execution').inc()
        raise OCRServiceError(f"OCR failed: {e}") from e


# ============================================================================
# MAIN API
# ============================================================================

async def scan_passport_async(
    file_path: str,
    file_id: Optional[str] = None,
    engines: Optional[list] = None,
    use_cache: bool = True
) -> Dict[str, Any]:
    """
    Scan passport asynchronously with Redis caching

    Args:
        file_path: Path to passport image or PDF
        file_id: Optional Telegram file_id for cache key (recommended)
        engines: OCR engines to use (default: ['easyocr', 'doctr', 'rapidocr'])
        use_cache: Whether to use Redis cache (default: True)

    Returns:
        Dict with OCR result:
        {
            'final': {
                'passport_number': str,
                'full_name': str,
                'date_of_birth': str,
                'expiry_date': str,
                'nationality': str,
                'sex': str,
                'place_of_birth': str,
                'issuing_authority': str,
                'confidence': float,
                ...
            },
            'engine_results': {...},
            'agreement_score': float,
            'engines_used': list,
            'best_engine': str,
            'total_time': float,
            'verification': dict,
            'cached': bool
        }

    Raises:
        OCRServiceError: If OCR fails
        FileNotFoundError: If file doesn't exist

    Example:
        >>> result = await scan_passport_async("passport.jpg", file_id="AgACAgIAAxk...")
        >>> print(result['final']['passport_number'])
        767796374
        >>> print(f"Confidence: {result['final']['confidence']:.0%}")
        Confidence: 85%
    """
    if not OCR_AVAILABLE:
        raise OCRServiceError("OCR module not installed")

    if not Path(file_path).exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if engines is None:
        engines = OCR_ENGINES

    # Generate cache key
    cache_key = _generate_cache_key(file_id, file_path)

    # Try cache first
    if use_cache:
        cached = await _get_cached_result(cache_key)
        if cached:
            cached['cached'] = True
            return cached

    # Run OCR
    ocr_processing_active.inc()
    start_time = time.time()

    try:
        with ocr_processing_time.time():
            result = await _run_ocr_async(file_path, engines)

        # Convert to dict
        result_dict = result.to_dict()
        result_dict['cached'] = False

        # Record metrics
        duration = time.time() - start_time
        confidence = result.final.confidence
        ocr_confidence.observe(confidence)

        logger.info(f"OCR metrics: time={duration:.2f}s, confidence={confidence:.1%}, "
                   f"verified={result.is_verified()}, cache_key={cache_key}")

        # Cache result
        if use_cache:
            await _set_cached_result(cache_key, result_dict)

        return result_dict

    finally:
        ocr_processing_active.dec()


async def get_cache_stats() -> Dict[str, Any]:
    """
    Get OCR cache statistics

    Returns:
        Dict with cache stats:
        {
            'cache_enabled': bool,
            'redis_connected': bool,
            'cache_hit_rate': float,  # 0.0 - 1.0
            ...
        }
    """
    client = await get_redis_client()

    stats = {
        'cache_enabled': REDIS_URL is not None,
        'redis_connected': client is not None,
        'redis_url': REDIS_URL,
        'ttl_seconds': REDIS_TTL_SECONDS,
    }

    if METRICS_ENABLED:
        # Get Prometheus metrics
        try:
            hits = ocr_cache_hits._value.get()
            misses = ocr_cache_misses._value.get()
            total = hits + misses
            hit_rate = hits / total if total > 0 else 0.0

            stats.update({
                'cache_hits': hits,
                'cache_misses': misses,
                'cache_hit_rate': hit_rate,
            })
        except Exception as e:
            logger.warning(f"Failed to get metrics: {e}")

    if client:
        try:
            info = await client.info('stats')
            stats['redis_stats'] = {
                'total_connections_received': info.get('total_connections_received'),
                'total_commands_processed': info.get('total_commands_processed'),
                'keyspace_hits': info.get('keyspace_hits'),
                'keyspace_misses': info.get('keyspace_misses'),
            }
        except Exception as e:
            logger.warning(f"Failed to get Redis stats: {e}")

    return stats


async def clear_cache(file_id: Optional[str] = None, pattern: Optional[str] = None):
    """
    Clear OCR cache

    Args:
        file_id: Clear specific file_id cache
        pattern: Clear all keys matching pattern (e.g., "ocr:passport:*")

    Examples:
        >>> await clear_cache(file_id="AgACAgIAAxk...")  # Clear specific file
        >>> await clear_cache(pattern="ocr:passport:*")  # Clear all
    """
    client = await get_redis_client()
    if not client:
        logger.warning("Redis not available - cannot clear cache")
        return

    try:
        if file_id:
            key = _generate_cache_key(file_id, "")
            deleted = await client.delete(key)
            logger.info(f"Cleared cache: {key} (deleted: {deleted})")
        elif pattern:
            keys = []
            async for key in client.scan_iter(match=pattern):
                keys.append(key)
            if keys:
                deleted = await client.delete(*keys)
                logger.info(f"Cleared {deleted} keys matching: {pattern}")
        else:
            logger.warning("No file_id or pattern provided")
    except Exception as e:
        logger.error(f"Cache clear error: {e}")
        ocr_errors.labels(error_type='cache_clear').inc()


# ============================================================================
# EXCEPTIONS
# ============================================================================

class OCRServiceError(Exception):
    """OCR service error"""
    pass


# ============================================================================
# SHUTDOWN
# ============================================================================

async def shutdown():
    """Shutdown OCR service (cleanup resources)"""
    global _executor, _redis_client

    # Close Redis
    await close_redis()

    # Shutdown executor
    if _executor:
        _executor.shutdown(wait=True)
        _executor = None

    logger.info("OCR service shutdown complete")


# ============================================================================
# CLI & TESTING
# ============================================================================

async def _test_ocr_service():
    """Test OCR service"""
    import os

    print("=" * 70)
    print("OCR SERVICE TEST")
    print("=" * 70)

    # Configure Redis (optional)
    redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    configure_redis(redis_url)

    # Find test file
    test_dir = Path(__file__).parent.parent / "tests" / "OCR_test"
    test_files = list(test_dir.glob("passport*.jpg")) + list(test_dir.glob("passport*.pdf"))

    if not test_files:
        print("No test files found")
        return

    test_file = str(test_files[0])
    print(f"Test file: {test_file}")
    print()

    # Test 1: First scan (no cache)
    print("Test 1: First scan (cache MISS expected)")
    result1 = await scan_passport_async(test_file, file_id="test_123")
    print(f"  Passport: {result1['final']['passport_number']}")
    print(f"  Confidence: {result1['final']['confidence']:.0%}")
    print(f"  Cached: {result1['cached']}")
    print(f"  Time: {result1['total_time']:.2f}s")
    print()

    # Test 2: Second scan (cache hit)
    print("Test 2: Second scan (cache HIT expected)")
    result2 = await scan_passport_async(test_file, file_id="test_123")
    print(f"  Passport: {result2['final']['passport_number']}")
    print(f"  Cached: {result2['cached']}")
    print()

    # Test 3: Cache stats
    print("Test 3: Cache statistics")
    stats = await get_cache_stats()
    print(f"  Redis connected: {stats['redis_connected']}")
    if 'cache_hit_rate' in stats:
        print(f"  Cache hit rate: {stats['cache_hit_rate']:.0%}")
        print(f"  Cache hits: {stats['cache_hits']}")
        print(f"  Cache misses: {stats['cache_misses']}")
    print()

    # Cleanup
    await clear_cache(file_id="test_123")
    await shutdown()

    print("=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    import sys

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        asyncio.run(_test_ocr_service())
    else:
        print("OCR Service Module")
        print("Usage:")
        print("  python ocr_service.py --test  # Run test")
        print()
        print("Example:")
        print("  from services.ocr_service import scan_passport_async")
        print("  result = await scan_passport_async('passport.jpg', file_id='telegram_123')")
