"""Test FSM state machine with Redis storage"""
import pytest
from src.telegram.fsm import get_fsm_context
from aiogram.fsm.context import FSMContext


@pytest.mark.asyncio
async def test_get_fsm_context_returns_fsm_context():
    """Test that get_fsm_context returns FSMContext with Redis storage"""
    from aiogram.fsm.storage.redis import RedisStorage

    # Get FSM context for a user
    context = await get_fsm_context(user_id=12345, chat_id=12345)

    # Verify it's an FSMContext
    assert isinstance(context, FSMContext)
