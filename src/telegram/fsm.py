"""FSM state machine configuration."""
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.fsm.strategy import FSMStrategy

_redis_storage: RedisStorage | None = None


async def get_fsm_context(user_id: int, chat_id: int) -> FSMContext:
    """Get FSM context for a user/chat.

    Args:
        user_id: Telegram user ID.
        chat_id: Telegram chat ID.

    Returns:
        FSMContext instance.
    """
    global _redis_storage

    if _redis_storage is None:
        # Initialize Redis storage
        import os
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        _redis_storage = RedisStorage.from_url(redis_url)

    # Create FSM context with storage
    from aiogram.fsm.context import FSMContext
    context = FSMContext(
        storage=_redis_storage,
        key=f"fsm:{user_id}:{chat_id}"
    )

    return context
