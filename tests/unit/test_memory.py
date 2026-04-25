import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.memory.short_term import ShortTermMemory


@pytest.mark.asyncio
async def test_save_and_retrieve_session():
    memory = ShortTermMemory()
    memory.client = AsyncMock()
    memory.client.get = AsyncMock(
        return_value='{"session_id": "123", "status": "complete"}'
    )
    memory.client.setex = AsyncMock(return_value=True)

    await memory.save_session("123", {"status": "complete"})
    result = await memory.get_session("123")

    assert result["status"] == "complete"


@pytest.mark.asyncio
async def test_get_session_returns_none_when_missing():
    memory = ShortTermMemory()
    memory.client = AsyncMock()
    memory.client.get = AsyncMock(return_value=None)

    result = await memory.get_session("nonexistent")
    assert result is None